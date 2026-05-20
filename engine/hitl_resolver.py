"""5-channel HITL request / resolution.

Per workflow.md §11 / ADR-006: HITL requests are written as JSON files
under `.workflow/hitl/pending/`. Five channels (Dashboard / Claude Code
permission / Telegram / win11toast / SMTP) compete to resolve them.
The first responder wins, enforced by an atomic
`os.replace(pending/req-X.json, approved-or-rejected/req-X.json)`.

This module owns the file-side mechanics; channel transports (Telegram
client, win11toast caller, SMTP relay) live in their own subagents and
import this class to perform the rename.

Hierarchy of directories::

    .workflow/hitl/
        pending/        active HITL requests
        approved/       resolved → user approved
        rejected/       resolved → user rejected
        timed-out/      no responder within window → auto-cancel
"""

from __future__ import annotations

import json
import os
import time
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from engine._errors import ConcurrentWriteError, EngineError, HITLError
from engine.sot import SingleWriterLock


class HitlChannel(StrEnum):
    """Identifies which channel resolved the request (for audit)."""

    DASHBOARD = "dashboard"
    CC_PERMISSION = "cc-permission"
    TELEGRAM = "telegram"
    WIN11TOAST = "win11toast"
    SMTP = "smtp"


class HitlStatus(StrEnum):
    """Filesystem-derived request status."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TIMED_OUT = "timed-out"
    ABSENT = "absent"


@dataclass(frozen=True)
class HitlResolution:
    """Result of a resolution call (or status query)."""

    request_id: str
    status: HitlStatus
    by: HitlChannel | None = None
    resolved_at: float | None = None


_SUBDIRS = ("pending", "approved", "rejected", "timed-out")


class HitlResolver:
    """File-mediated 5-channel HITL request handler.

    Args:
        hitl_dir: Root for the four sub-directories (typically
            `<project>/.workflow/hitl/`).
    """

    def __init__(self, hitl_dir: Path) -> None:
        self.hitl_dir = hitl_dir
        for sub in _SUBDIRS:
            (self.hitl_dir / sub).mkdir(parents=True, exist_ok=True)

    # ----------------------------------------------------------------- Request

    def request(
        self,
        request_id: str,
        payload: Mapping[str, object],
        *,
        timeout_seconds: float = 600.0,
    ) -> Path:
        """Write a pending request atomically.

        Args:
            request_id: Unique id (typically `req-<uuid>`).
            payload: JSON-serializable mapping; merged with bookkeeping fields.
            timeout_seconds: Used by `resolve_timeouts` to auto-cancel.

        Returns:
            Path to the pending file.

        Raises:
            EngineError: If a request with the same id is already pending
                (callers must use fresh ids per HITL event).
        """
        pending_path = self.hitl_dir / "pending" / f"{request_id}.json"
        if pending_path.exists():
            raise EngineError(
                f"HITL request '{request_id}' already pending",
                context={"path": str(pending_path)},
            )

        record: dict[str, object] = {
            "request_id": request_id,
            "created_at": time.time(),
            "timeout_seconds": timeout_seconds,
            "payload": dict(payload),
        }
        body = json.dumps(record, ensure_ascii=False, sort_keys=True)
        tmp = pending_path.with_suffix(".json.tmp")
        tmp.write_text(body, encoding="utf-8")
        os.replace(tmp, pending_path)
        return pending_path

    # ----------------------------------------------------------------- Resolve

    def resolve(
        self,
        request_id: str,
        *,
        approve: bool,
        by: HitlChannel,
    ) -> HitlResolution:
        """Atomically move pending → approved or rejected.

        First responder wins: a subsequent call returns
        ``HitlStatus.ABSENT`` (with the prior decision unchanged).

        Args:
            request_id: As written to ``pending/``.
            approve: True for approve; False for reject.
            by: Channel that responded.

        Returns:
            HitlResolution describing the outcome. If the file was already
            absent (resolved by another channel), `status=ABSENT`.

        Raises:
            HITLError: For unexpected filesystem failures during rename.
        """
        src = self.hitl_dir / "pending" / f"{request_id}.json"
        sub = "approved" if approve else "rejected"
        dst_dir = self.hitl_dir / sub
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / f"{request_id}.json"

        # Per-request lock gives true mutual exclusion across threads /
        # processes. Windows os.replace alone does not catch the race
        # between `src.exists()` and the rename. With this lock, only one
        # responder ever performs the rename; everyone else sees ABSENT
        # once they acquire the lock and observe the missing pending file.
        lock_path = self.hitl_dir / f".{request_id}.resolve.lock"
        try:
            with SingleWriterLock(
                lock_path,
                timeout_seconds=2.0,
                poll_interval_seconds=0.01,
            ):
                if not src.exists():
                    return HitlResolution(
                        request_id=request_id,
                        status=HitlStatus.ABSENT,
                    )
                try:
                    os.replace(src, dst)
                except FileNotFoundError:
                    return HitlResolution(
                        request_id=request_id,
                        status=HitlStatus.ABSENT,
                    )
                except OSError as e:
                    raise HITLError(
                        f"HITL resolve rename failed: {e}",
                        context={"src": str(src), "dst": str(dst)},
                    ) from e
        except ConcurrentWriteError:
            # A peer responder held the lock longer than our budget; by the
            # time we would have acquired, src is gone. ABSENT.
            return HitlResolution(
                request_id=request_id,
                status=HitlStatus.ABSENT,
            )

        # Append the audit suffix to the resolved file (not touching JSON
        # body to keep parseability — we use a separate sidecar comment).
        resolved_at = time.time()
        meta = {
            "resolved_by": by.value,
            "resolved_at": resolved_at,
        }
        sidecar = dst.with_suffix(".resolved.json")
        sidecar.write_text(
            json.dumps(meta, ensure_ascii=False, sort_keys=True),
            encoding="utf-8",
        )

        return HitlResolution(
            request_id=request_id,
            status=HitlStatus.APPROVED if approve else HitlStatus.REJECTED,
            by=by,
            resolved_at=resolved_at,
        )

    # ----------------------------------------------------------------- Status

    def status(self, request_id: str) -> HitlStatus:
        """Return the current filesystem-derived status of a request."""
        if (self.hitl_dir / "approved" / f"{request_id}.json").exists():
            return HitlStatus.APPROVED
        if (self.hitl_dir / "rejected" / f"{request_id}.json").exists():
            return HitlStatus.REJECTED
        if (self.hitl_dir / "timed-out" / f"{request_id}.json").exists():
            return HitlStatus.TIMED_OUT
        if (self.hitl_dir / "pending" / f"{request_id}.json").exists():
            return HitlStatus.PENDING
        return HitlStatus.ABSENT

    def read(self, request_id: str) -> dict[str, object] | None:
        """Return the request body from whichever subdir holds it."""
        for sub in _SUBDIRS:
            p = self.hitl_dir / sub / f"{request_id}.json"
            if p.exists():
                return json.loads(p.read_text(encoding="utf-8"))
        return None

    # --------------------------------------------------------------- Timeouts

    def resolve_timeouts(self, *, now: float | None = None) -> list[str]:
        """Move pending requests past their timeout into ``timed-out/``.

        Returns the list of timed-out request ids.
        """
        cur_time = now if now is not None else time.time()
        timed_out: list[str] = []
        pending_dir = self.hitl_dir / "pending"
        for path in sorted(pending_dir.glob("*.json")):
            try:
                body = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            created_at = float(body.get("created_at", 0.0))
            timeout_s = float(body.get("timeout_seconds", 600.0))
            if cur_time - created_at < timeout_s:
                continue
            dst = self.hitl_dir / "timed-out" / path.name
            try:
                os.replace(path, dst)
                timed_out.append(body.get("request_id", path.stem))
            except FileNotFoundError:
                continue  # Resolved between glob and rename.
        return timed_out
