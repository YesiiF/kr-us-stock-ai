"""Tests for engine.journal.Journal."""

from __future__ import annotations

from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from engine._errors import JournalError
from engine.journal import Journal


def test_append_creates_dated_file(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    j.append({"event": "phase_start", "phase": "research"})
    today = datetime.now(UTC).date()
    path = j.path_for_day(today)
    assert path.exists()
    contents = path.read_text(encoding="utf-8").strip().splitlines()
    assert len(contents) == 1


def test_append_auto_stamps_timestamp(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    j.append({"event": "thesis_generated"})
    events = j.read_day(datetime.now(UTC).date())
    assert len(events) == 1
    assert "ts" in events[0]
    # ISO 8601 with tz offset.
    parsed = datetime.fromisoformat(events[0]["ts"])
    assert parsed.tzinfo is not None


def test_append_preserves_explicit_timestamp(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    explicit = "2024-01-01T12:34:56+00:00"
    j.append({"event": "test", "ts": explicit})
    events = j.read_day(date(2024, 1, 1))
    assert events[0]["ts"] == explicit


def test_append_routes_to_correct_date_file(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    j.append({"event": "a", "ts": "2024-01-01T00:00:00+00:00"})
    j.append({"event": "b", "ts": "2024-01-02T00:00:00+00:00"})
    assert len(j.read_day(date(2024, 1, 1))) == 1
    assert len(j.read_day(date(2024, 1, 2))) == 1


def test_append_rejects_oversized_event(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal", max_line_bytes=128)
    # Construct an event whose serialized size exceeds the limit.
    big = {"event": "x", "payload": "X" * 200}
    with pytest.raises(JournalError) as excinfo:
        j.append(big)
    assert "exceeds atomic-write limit" in str(excinfo.value)


def test_append_rejects_unserializable_event(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    with pytest.raises(JournalError):
        j.append({"event": "bad", "fn": lambda: None})  # type: ignore[dict-item]


def test_read_day_returns_empty_when_file_missing(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    assert j.read_day(date(2020, 1, 1)) == []


def test_multiple_appends_are_ordered(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    j.append({"event": "first", "ts": "2024-01-01T00:00:00+00:00"})
    j.append({"event": "second", "ts": "2024-01-01T00:00:01+00:00"})
    j.append({"event": "third", "ts": "2024-01-01T00:00:02+00:00"})
    events = j.read_day(date(2024, 1, 1))
    assert [e["event"] for e in events] == ["first", "second", "third"]


def test_jsonl_is_actually_one_object_per_line(workflow_dir: Path) -> None:
    j = Journal(workflow_dir / "journal")
    j.append({"event": "a", "ts": "2024-01-01T00:00:00+00:00"})
    j.append({"event": "b", "ts": "2024-01-01T00:00:00+00:00"})
    path = j.path_for_day(date(2024, 1, 1))
    raw = path.read_text(encoding="utf-8")
    # Exactly two lines, each ending with newline.
    assert raw.count("\n") == 2
    assert raw.endswith("\n")
