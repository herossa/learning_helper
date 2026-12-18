from datetime import datetime, timedelta, timezone

import pytest

from learning_helper.challenge_time import ChallengeTimeTracker
from learning_helper.persistence.db import Store
from learning_helper.stats import data


class FakeClock:
    def __init__(self, moment: datetime) -> None:
        self.moment = moment
        self.monotonic_value = 0.0

    def now(self) -> datetime:
        return self.moment

    def monotonic(self) -> float:
        return self.monotonic_value


def test_tracker_records_window_duration_and_attempt(store: Store) -> None:
    clock = FakeClock(datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc))
    tracker = ChallengeTimeTracker(
        store, now=clock.now, monotonic=clock.monotonic
    )
    assert tracker.active is False

    tracker.start(module_id="colors", level=2)
    assert tracker.active is True
    clock.monotonic_value += 7.345
    clock.moment += timedelta(milliseconds=7345)

    window_id = tracker.finish(outcome="correct", attempt_id=42)
    assert window_id == 1
    assert tracker.active is False

    windows = data.load_challenge_windows(store.db_path)
    assert len(windows) == 1
    window = windows[0]
    assert window.started_at == datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc)
    assert window.ended_at == window.started_at + timedelta(milliseconds=7345)
    assert window.duration_ms == 7345
    assert window.module_id == "colors"
    assert window.level == 2
    assert window.outcome == "correct"
    assert window.attempt_id == 42


def test_finish_is_idempotent(store: Store) -> None:
    clock = FakeClock(datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc))
    tracker = ChallengeTimeTracker(
        store, now=clock.now, monotonic=clock.monotonic
    )
    tracker.start(module_id="math", level=1)
    clock.monotonic_value += 2
    assert tracker.finish(outcome="wrong") == 1
    assert tracker.finish(outcome="interrupted") is None
    assert len(data.load_challenge_windows(store.db_path)) == 1


def test_interrupted_window_has_no_attempt(store: Store) -> None:
    clock = FakeClock(datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc))
    tracker = ChallengeTimeTracker(
        store, now=clock.now, monotonic=clock.monotonic
    )
    tracker.start(module_id="reading", level=3)
    clock.monotonic_value += 4
    tracker.finish(outcome="adult_pause")

    window = data.load_challenge_windows(store.db_path)[0]
    assert window.outcome == "adult_pause"
    assert window.attempt_id is None
    assert window.duration_ms == 4000


def test_start_while_active_interrupts_previous_window(store: Store) -> None:
    clock = FakeClock(datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc))
    tracker = ChallengeTimeTracker(
        store, now=clock.now, monotonic=clock.monotonic
    )
    tracker.start(module_id="colors", level=1)
    clock.monotonic_value += 3
    tracker.start(module_id="math", level=1)
    clock.monotonic_value += 5
    tracker.finish(outcome="correct", attempt_id=7)

    windows = data.load_challenge_windows(store.db_path)
    assert [(window.module_id, window.outcome) for window in windows] == [
        ("colors", "interrupted"),
        ("math", "correct"),
    ]
    assert [window.duration_ms for window in windows] == [3000, 5000]


def test_invalid_outcome_is_rejected(store: Store) -> None:
    clock = FakeClock(datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc))
    tracker = ChallengeTimeTracker(
        store, now=clock.now, monotonic=clock.monotonic
    )
    tracker.start(module_id="colors", level=1)
    with pytest.raises(ValueError):
        tracker.finish(outcome="desconhecido")
    assert tracker.active is True
    assert data.load_challenge_windows(store.db_path) == []
