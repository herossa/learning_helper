import sqlite3
from datetime import datetime, timedelta, timezone

import pytest

from learning_helper.persistence.db import Store
from learning_helper.reminder_time import ReminderTimeTracker


def test_tracker_records_duration_outcome_and_message(tmp_path) -> None:
    store = Store(tmp_path / "learning_helper.db")
    try:
        starts = [
            datetime(2026, 12, 18, 21, 0, tzinfo=timezone.utc),
            datetime(2026, 12, 18, 21, 0, 45, tzinfo=timezone.utc),
        ]
        ticks = [100.0, 112.5]
        tracker = ReminderTimeTracker(
            store,
            kind="poop",
            now=lambda: starts.pop(0),
            monotonic=lambda: ticks.pop(0),
        )
        tracker.start(message="Mensagem teste")
        assert tracker.active is True
        row_id = tracker.finish(outcome="done")
        assert row_id == 1
        assert tracker.active is False
    finally:
        store.close()

    conn = sqlite3.connect(tmp_path / "learning_helper.db")
    try:
        row = conn.execute(
            "SELECT kind, started_at, ended_at, duration_ms, outcome, message "
            "FROM reminder_windows WHERE id = 1"
        ).fetchone()
    finally:
        conn.close()
    assert row[:1] == ("poop",)
    assert row[1] == "2026-12-18T21:00:00.000000Z"
    assert row[2] == "2026-12-18T21:00:45.000000Z"
    assert row[3] == 12_500
    assert row[4:] == ("done", "Mensagem teste")


def test_tracker_rejects_unknown_outcome_and_handles_inactive(tmp_path) -> None:
    store = Store(tmp_path / "learning_helper.db")
    try:
        tracker = ReminderTimeTracker(store)
        assert tracker.finish(outcome="done") is None
        tracker.start(message="oi")
        with pytest.raises(ValueError):
            tracker.finish(outcome="desconhecido")
        assert tracker.active is True
        tracker.start(message="próxima")
        assert tracker.active is True
    finally:
        store.close()

    conn = sqlite3.connect(tmp_path / "learning_helper.db")
    try:
        rows = conn.execute(
            "SELECT outcome, message FROM reminder_windows ORDER BY id"
        ).fetchall()
    finally:
        conn.close()
    assert rows == [("interrupted", "oi")]
