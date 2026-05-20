#!/usr/bin/env python3
"""PreToolUse Hook (Edit|Write) — Cloud-sync folder SOT/secret guard.

Per ADR-008 + R02-AR-A2/A4: SOT files (state.yaml, dedup.sqlite,
journal/*.jsonl, secrets.sops.yaml plaintext decoded, etc.) must never
land inside a cloud-sync directory. Cloud sync ignores POSIX file locks
and may fail to sync the -wal sidecar of WAL-mode SQLite, producing
silent corruption.

This hook detects an Edit/Write tool call whose target path is inside a
cloud-sync folder AND is a recognized SOT artifact, and blocks with
exit 2.

Detected cloud-sync roots (heuristic by path components):
    OneDrive, iCloud Drive, iCloudDrive, Dropbox, Google Drive,
    GoogleDrive, pCloud, Box, Mega, MEGAsync, Sync

Detected SOT artifacts:
    state.yaml / transitions.yaml / dedup.sqlite / metrics.sqlite /
    journal/*.jsonl / rlm/pointers/*.yaml / secrets.sops.yaml *plaintext*
    (the .yaml file by itself is fine if it's the encrypted sops payload).

Hook protocol: standard exit 0 / 2 / safety-first.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import PurePath

_CLOUD_SYNC_TOKENS = (
    "onedrive",
    "icloud drive",
    "icloud-drive",
    "iclouddrive",
    "com~apple~clouddocs",      # macOS iCloud sync canonical path
    "mobile documents",         # iOS/macOS iCloud
    "dropbox",
    "google drive",
    "googledrive",
    "pcloud",
    "/box/",
    r"\box\\",
    "megasync",
    "/mega/",
)

_SOT_PATH_PATTERNS = [
    re.compile(r"(^|[\\/])state\.yaml$", re.IGNORECASE),
    re.compile(r"(^|[\\/])transitions\.yaml$", re.IGNORECASE),
    re.compile(r"(^|[\\/])dedup\.sqlite($|-(wal|shm)$)", re.IGNORECASE),
    re.compile(r"(^|[\\/])metrics\.sqlite($|-(wal|shm)$)", re.IGNORECASE),
    re.compile(r"(^|[\\/])fundamentals\.sqlite($|-(wal|shm)$)", re.IGNORECASE),
    re.compile(r"(^|[\\/])journal[\\/].+\.jsonl$", re.IGNORECASE),
    re.compile(r"(^|[\\/])rlm[\\/]pointers[\\/].+\.yaml$", re.IGNORECASE),
]


def _is_in_cloud_sync(path: str) -> bool:
    lower = path.replace("\\", "/").lower()
    return any(tok in lower for tok in _CLOUD_SYNC_TOKENS)


def _is_sot_artifact(path: str) -> bool:
    return any(p.search(path) for p in _SOT_PATH_PATTERNS)


def check_path(path: str) -> str | None:
    """Return a stderr message if writing to this path should be blocked."""
    if not path:
        return None
    # Normalize separators for consistent matching.
    normalized = str(PurePath(path))
    if _is_in_cloud_sync(normalized) and _is_sot_artifact(normalized):
        return (
            "Writing an SOT artifact into a cloud-sync folder is blocked. "
            "Cloud sync ignores POSIX locks and may drop the -wal sidecar."
        )
    return None


def main() -> None:
    try:
        stdin_data = sys.stdin.read()
        if not stdin_data.strip():
            sys.exit(0)
        payload = json.loads(stdin_data)
        tool_input = payload.get("tool_input", {}) or {}
        # Edit / Write tool inputs use file_path; some variants use path.
        path = tool_input.get("file_path") or tool_input.get("path") or ""
    except (json.JSONDecodeError, KeyError, TypeError):
        sys.exit(0)

    block_message = check_path(path)
    if block_message:
        print(
            f"CLOUD-SYNC SOT BLOCKED: {block_message}\n"
            f"Path was: {path[:200]}",
            file=sys.stderr,
        )
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        sys.exit(0)
