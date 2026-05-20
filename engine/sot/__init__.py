"""Source-of-Truth (SOT) primitives.

This subpackage implements low-level locking and atomic-write primitives
that the higher-level state / dedup / journal modules build on.

Modules:
    single_writer_lock: File-based exclusive lock with timeout.
"""

from __future__ import annotations

from engine.sot.single_writer_lock import SingleWriterLock

__all__ = ["SingleWriterLock"]
