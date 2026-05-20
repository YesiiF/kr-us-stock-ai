"""RLM pointer-chain loader.

Each session, on `Stop`, distills its work into one YAML pointer file::

    rlm/pointers/{session_id}.yaml

with the schema validated by `Pointer`. New sessions, on
`SessionStart`, follow the chain (`parent_pointer` link) up to
``max_depth`` and concatenate the ``summary`` fields. The full session
transcript is NEVER reloaded.

Invariants
----------
- **Append-only**: writing a pointer with the same `session_id` as an
  existing file raises `EngineError`. Pointers are NEVER rewritten.
- **Chain resolution**: a chain MUST resolve. A dangling `parent_pointer`
  raises `EngineError` so a future fix surfaces immediately.
- **Read-mostly index**: `index.sqlite` is updated alongside the pointer
  write. Readers use the index for fast `latest_for_workflow` lookups.

The actual LLM-driven distillation (turn transcript → summary) lives in
the `generate_context_summary.py` Hook; this module is the data plane.
"""

from __future__ import annotations

import sqlite3
import time
from collections.abc import Iterable
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

from engine._errors import EngineError


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Artifact(_Strict):
    """One key artifact referenced from a pointer.

    Attributes:
        path: Project-relative path to the artifact.
        role: Short tag explaining what this artifact represents
            (e.g. "thesis_input", "order_decision", "journal_tail").
        sha256: Optional content hash for integrity check.
    """

    path: str
    role: str
    sha256: str | None = None


class Pointer(_Strict):
    """One RLM pointer.

    Attributes:
        session_id: Identifier of the session that wrote this pointer.
        parent_pointer: Filename (basename) of the previous session's
            pointer, or None for the chain root.
        workflow_id: Workflow instance the session belongs to.
        phase: Optional phase identifier.
        key_artifacts: Files this session touched / produced.
        summary: Multi-line summary (the only string a future session
            reads back; keep concise — under ~200 words).
        next_session_hint: Optional hint for the next session ("Phase 4
            post-trade is next; run journal-committer then cost-tracker").
        created_at: Unix timestamp; auto-stamped on write if absent.
    """

    session_id: str
    parent_pointer: str | None = None
    workflow_id: str
    phase: str | None = None
    key_artifacts: list[Artifact] = Field(default_factory=list)
    summary: str
    next_session_hint: str | None = None
    created_at: float = Field(default_factory=time.time)


class RecursiveLoader:
    """Append-only pointer store + recursive chain reader.

    Args:
        rlm_dir: Directory under which `pointers/` and `index.sqlite` live.
    """

    _SCHEMA = """
    CREATE TABLE IF NOT EXISTS rlm_index (
        session_id TEXT PRIMARY KEY,
        parent_pointer TEXT,
        workflow_id TEXT NOT NULL,
        phase TEXT,
        created_at REAL NOT NULL,
        file_path TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_rlm_workflow
        ON rlm_index(workflow_id, created_at DESC);
    """

    def __init__(self, rlm_dir: Path) -> None:
        self.rlm_dir = rlm_dir
        self.pointers_dir = rlm_dir / "pointers"
        self.index_path = rlm_dir / "index.sqlite"
        self.pointers_dir.mkdir(parents=True, exist_ok=True)
        self._conn = self._open_index()

    def _open_index(self) -> sqlite3.Connection:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(
            str(self.index_path),
            isolation_level=None,
            check_same_thread=False,
        )
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 2000;")
        with conn:
            conn.executescript(self._SCHEMA)
        return conn

    # ------------------------------------------------------------------ Write

    def write_pointer(self, pointer: Pointer) -> Path:
        """Persist a pointer; refuses to overwrite an existing session_id.

        Returns:
            Path to the written YAML file.

        Raises:
            EngineError: If a pointer for the same session_id already exists
                (append-only invariant) OR if `parent_pointer` is set but
                does not resolve to an existing pointer (chain integrity).
        """
        path = self.pointers_dir / f"{pointer.session_id}.yaml"
        if path.exists():
            raise EngineError(
                f"RLM pointer already exists for session_id "
                f"'{pointer.session_id}' (append-only invariant)",
                context={"path": str(path)},
            )
        if pointer.parent_pointer is not None:
            parent_path = self.pointers_dir / f"{pointer.parent_pointer}.yaml"
            if not parent_path.exists():
                raise EngineError(
                    f"Parent pointer '{pointer.parent_pointer}' does not "
                    "exist; chain would dangle",
                    context={"session_id": pointer.session_id},
                )

        path.write_text(
            yaml.safe_dump(pointer.model_dump(), sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        # Update index after the file is on disk so a reader is never told
        # the file exists when it does not yet.
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO rlm_index "
                "(session_id, parent_pointer, workflow_id, phase, "
                "created_at, file_path) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    pointer.session_id,
                    pointer.parent_pointer,
                    pointer.workflow_id,
                    pointer.phase,
                    pointer.created_at,
                    str(path),
                ),
            )
        return path

    # ------------------------------------------------------------------ Read

    def read_pointer(self, session_id: str) -> Pointer:
        path = self.pointers_dir / f"{session_id}.yaml"
        if not path.exists():
            raise EngineError(
                f"RLM pointer not found for session_id '{session_id}'",
                context={"path": str(path)},
            )
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise EngineError(
                f"RLM pointer '{session_id}' is malformed (root not a mapping)",
                context={"path": str(path)},
            )
        try:
            return Pointer.model_validate(raw)
        except Exception as e:
            raise EngineError(
                f"RLM pointer '{session_id}' failed schema validation: {e}",
                context={"session_id": session_id},
            ) from e

    def load_chain(
        self, session_id: str, *, max_depth: int = 10
    ) -> list[Pointer]:
        """Return pointers from `session_id` walking backwards via parent links.

        The first element is the requested session; subsequent elements are
        its ancestors. Length is capped at ``max_depth``.

        Raises:
            EngineError: If a parent link points to a missing file. (We
                surface dangling chains so they get fixed; a silent skip
                would hide the regression.)
        """
        chain: list[Pointer] = []
        current: str | None = session_id
        for _ in range(max_depth):
            if current is None:
                break
            pointer = self.read_pointer(current)
            chain.append(pointer)
            current = pointer.parent_pointer
        return chain

    def latest_for_workflow(self, workflow_id: str) -> Pointer | None:
        """Return the most recent pointer for a workflow_id, or None."""
        row = self._conn.execute(
            "SELECT session_id FROM rlm_index WHERE workflow_id = ? "
            "ORDER BY created_at DESC LIMIT 1",
            (workflow_id,),
        ).fetchone()
        if row is None:
            return None
        return self.read_pointer(row[0])

    def list_sessions(self, workflow_id: str) -> list[str]:
        """Return session ids for a workflow, newest first."""
        rows = self._conn.execute(
            "SELECT session_id FROM rlm_index WHERE workflow_id = ? "
            "ORDER BY created_at DESC",
            (workflow_id,),
        ).fetchall()
        return [r[0] for r in rows]

    def summaries(self, pointers: Iterable[Pointer]) -> list[str]:
        """Return the summary field of each pointer (preserving order).

        This is the cheap accessor a SessionStart hook calls to construct
        the "recent context" briefing without reading anything more.
        """
        return [p.summary for p in pointers]

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> RecursiveLoader:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
