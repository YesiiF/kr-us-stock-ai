"""Concurrency / atomicity property tests for engine.journal.Journal.

Invariants:
    1. N concurrent appends produce exactly N JSON lines (no torn writes).
    2. Each line is valid JSON.
    3. The set of event IDs written equals the set of event IDs scheduled.
"""

from __future__ import annotations

import json
import threading
from datetime import date

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from engine.journal import Journal


@pytest.mark.property
@settings(max_examples=5, deadline=None)
@given(n_threads=st.integers(min_value=2, max_value=8), per_thread=st.integers(min_value=5, max_value=20))
def test_concurrent_append_produces_exact_line_count(
    tmp_path_factory: pytest.TempPathFactory,
    n_threads: int,
    per_thread: int,
) -> None:
    base = tmp_path_factory.mktemp("journal-conc")
    j = Journal(base / "journal")
    fixed_ts = "2024-01-01T00:00:00+00:00"

    def worker(thread_id: int) -> None:
        for i in range(per_thread):
            j.append({
                "event": "test",
                "thread": thread_id,
                "i": i,
                "ts": fixed_ts,
            })

    threads = [threading.Thread(target=worker, args=(t,)) for t in range(n_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    expected_count = n_threads * per_thread
    events = j.read_day(date(2024, 1, 1))
    assert len(events) == expected_count

    # All lines valid JSON.
    path = j.path_for_day(date(2024, 1, 1))
    raw = path.read_text(encoding="utf-8")
    lines = [line for line in raw.split("\n") if line.strip()]
    for line in lines:
        json.loads(line)  # No partial JSON; would raise otherwise.

    # All (thread, i) IDs accounted for.
    seen = {(e["thread"], e["i"]) for e in events}
    expected = {(t, i) for t in range(n_threads) for i in range(per_thread)}
    assert seen == expected
