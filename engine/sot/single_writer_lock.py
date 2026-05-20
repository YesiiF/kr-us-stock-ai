"""Cross-platform single-writer file lock.

Wraps `portalocker` to provide:
    - Exclusive, blocking-with-timeout acquisition.
    - Context-manager interface.
    - Structured `ConcurrentWriteError` on timeout (vs raw `LockException`).

Usage::

    from pathlib import Path
    from engine.sot import SingleWriterLock

    with SingleWriterLock(Path(".workflow/state.yaml.lock"), timeout_seconds=10):
        # Single-writer critical section.
        ...

Design notes:
    - Lock file is separate from the data file (so the data file itself can be
      atomically replaced via `os.replace` without disturbing the lock).
    - Lock file is auto-created on first acquisition; never deleted (cheap to
      keep around, removes a race on creation/deletion).
    - `portalocker.LOCK_EX` is used (exclusive). For read-mostly cases (RLM
      index), callers should not use this lock at all and rely on SQLite WAL.
"""

from __future__ import annotations

import time
from contextlib import AbstractContextManager
from pathlib import Path
from types import TracebackType
from typing import IO

import portalocker

from engine._errors import ConcurrentWriteError


class SingleWriterLock(AbstractContextManager["SingleWriterLock"]):
    """Exclusive file lock with timeout.

    Args:
        lock_path: Path to the lock file (created on first acquisition).
        timeout_seconds: Maximum seconds to wait for acquisition.
        poll_interval_seconds: Polling interval between attempts.

    Raises:
        ConcurrentWriteError: If the lock cannot be acquired within timeout.
    """

    def __init__(
        self,
        lock_path: Path,
        *,
        timeout_seconds: float = 10.0,
        poll_interval_seconds: float = 0.05,
    ) -> None:
        self.lock_path = lock_path
        self.timeout_seconds = timeout_seconds
        self.poll_interval_seconds = poll_interval_seconds
        self._fh: IO[bytes] | None = None

    def __enter__(self) -> SingleWriterLock:
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock_path.touch(exist_ok=True)

        # Open in binary-append: do not truncate, do not interfere with content.
        self._fh = self.lock_path.open("ab")

        deadline = time.monotonic() + self.timeout_seconds
        while True:
            try:
                portalocker.lock(self._fh, portalocker.LOCK_EX | portalocker.LOCK_NB)
                return self
            except portalocker.LockException:
                if time.monotonic() >= deadline:
                    self._fh.close()
                    self._fh = None
                    raise ConcurrentWriteError(
                        f"Failed to acquire lock {self.lock_path} within "
                        f"{self.timeout_seconds}s",
                        context={"lock_path": str(self.lock_path)},
                    ) from None
                time.sleep(self.poll_interval_seconds)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self._fh is not None:
            try:
                portalocker.unlock(self._fh)
            finally:
                self._fh.close()
                self._fh = None

    @property
    def is_held(self) -> bool:
        """Return True if the lock is currently held by this instance."""
        return self._fh is not None
