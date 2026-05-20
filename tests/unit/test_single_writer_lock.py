"""Tests for engine.sot.single_writer_lock.SingleWriterLock."""

from __future__ import annotations

import multiprocessing as mp
import time
from pathlib import Path

import pytest

from engine._errors import ConcurrentWriteError
from engine.sot import SingleWriterLock


def test_lock_acquires_and_releases(tmp_path: Path) -> None:
    lock_path = tmp_path / "test.lock"
    with SingleWriterLock(lock_path, timeout_seconds=1.0) as lock:
        assert lock.is_held is True
    # After context exit, no longer held.
    assert SingleWriterLock(lock_path, timeout_seconds=1.0).is_held is False


def test_lock_creates_parent_directory(tmp_path: Path) -> None:
    lock_path = tmp_path / "nested" / "deep" / "test.lock"
    with SingleWriterLock(lock_path, timeout_seconds=1.0):
        pass
    assert lock_path.parent.is_dir()


def test_lock_times_out_when_already_held(tmp_path: Path) -> None:
    lock_path = tmp_path / "test.lock"
    with SingleWriterLock(lock_path, timeout_seconds=5.0):
        # Second acquisition from same process: portalocker disallows
        # nested locks on the same file handle but reacquiring on a fresh
        # handle in another process is the canonical case. Simulate via
        # short timeout from a different thread (process-equivalent on
        # POSIX/Windows for portalocker).
        with pytest.raises(ConcurrentWriteError) as excinfo, SingleWriterLock(
            lock_path,
            timeout_seconds=0.2,
            poll_interval_seconds=0.05,
        ):
            pass
        assert "Failed to acquire lock" in str(excinfo.value)
        assert excinfo.value.context["lock_path"] == str(lock_path)


def _hold_lock_subprocess(
    lock_path_str: str,
    hold_seconds: float,
    ready_event: mp.synchronize.Event,  # type: ignore[name-defined]
) -> None:
    """Subprocess helper: acquire lock, signal parent, hold for `hold_seconds`."""
    with SingleWriterLock(Path(lock_path_str), timeout_seconds=5.0):
        ready_event.set()
        time.sleep(hold_seconds)


@pytest.mark.slow
def test_lock_is_mutually_exclusive_across_processes(tmp_path: Path) -> None:
    """Two processes contending for the same lock: only one holds at a time."""
    lock_path = tmp_path / "cross-proc.lock"
    ctx = mp.get_context("spawn")
    ready = ctx.Event()
    p = ctx.Process(
        target=_hold_lock_subprocess,
        args=(str(lock_path), 2.0, ready),
    )
    p.start()
    try:
        # Wait for the child to actually acquire the lock.
        assert ready.wait(timeout=10.0), "Child failed to signal lock acquisition"
        with pytest.raises(ConcurrentWriteError), SingleWriterLock(
            lock_path,
            timeout_seconds=0.3,
            poll_interval_seconds=0.05,
        ):
            pass
    finally:
        p.join(timeout=10)
        assert p.exitcode == 0


def test_lock_context_manager_exits_cleanly_on_exception(tmp_path: Path) -> None:
    lock_path = tmp_path / "test.lock"

    class _Boom(RuntimeError):
        pass

    with pytest.raises(_Boom), SingleWriterLock(lock_path, timeout_seconds=1.0):
        raise _Boom

    # Lock must be re-acquirable.
    with SingleWriterLock(lock_path, timeout_seconds=1.0):
        pass
