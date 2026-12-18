from datetime import datetime, timedelta, timezone

import pytest

from learning_helper.poop_reminder import (
    MESSAGES,
    MessagePicker,
    next_reminder_at,
    parse_clock_minutes,
)

TZ = timezone(timedelta(hours=-3))


def _local(year: int, month: int, day: int, hour: int, minute: int) -> datetime:
    return datetime(year, month, day, hour, minute, tzinfo=TZ)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("00:00", 0),
        ("18:00", 18 * 60),
        ("20:30", 20 * 60 + 30),
        ("23:59", 23 * 60 + 59),
        (" 07:05 ", 7 * 60 + 5),
    ],
)
def test_parse_clock_minutes_accepts_valid_times(raw: str, expected: int) -> None:
    assert parse_clock_minutes(raw) == expected


@pytest.mark.parametrize(
    "raw",
    ["", "7:00", "18:0", "24:00", "18:60", "-1:00", "18h00", "abc", "18:00:00"],
)
def test_parse_clock_minutes_rejects_invalid_times(raw: str) -> None:
    assert parse_clock_minutes(raw) is None


def test_message_picker_cycles_without_immediate_repeat() -> None:
    picker = MessagePicker(rng=__import__("random").Random(1))
    picked = [picker.next() for _ in range(len(MESSAGES) * 3)]
    assert set(picked[: len(MESSAGES)]) == set(MESSAGES)
    for previous, current in zip(picked, picked[1:]):
        assert current != previous


def test_next_reminder_before_window_schedules_start() -> None:
    now = _local(2026, 12, 18, 17, 0)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
    ) == _local(2026, 12, 18, 18, 0)


def test_next_reminder_inside_window_is_due_now() -> None:
    now = _local(2026, 12, 18, 18, 30)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
    ) == now


def test_next_reminder_after_window_is_next_day() -> None:
    now = _local(2026, 12, 18, 20, 1)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
    ) == _local(2026, 12, 19, 18, 0)


@pytest.mark.parametrize(
    "now",
    [
        _local(2026, 12, 18, 17, 0),
        _local(2026, 12, 18, 18, 30),
        _local(2026, 12, 18, 20, 30),
    ],
)
def test_done_today_suppresses_until_next_day(now: datetime) -> None:
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        done_day="2026-12-18",
    ) == _local(2026, 12, 19, 18, 0)


def test_done_yesterday_does_not_suppress_today() -> None:
    now = _local(2026, 12, 18, 18, 30)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        done_day="2026-12-17",
    ) == now


def test_next_allowed_within_window_is_respected() -> None:
    now = _local(2026, 12, 18, 18, 30)
    allowed = _local(2026, 12, 18, 18, 45).astimezone(timezone.utc)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == _local(2026, 12, 18, 18, 45)


def test_next_allowed_in_the_past_inside_window_is_due_now() -> None:
    now = _local(2026, 12, 18, 18, 30)
    allowed = _local(2026, 12, 18, 18, 20)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == now


def test_next_allowed_beyond_grace_skips_to_next_day() -> None:
    now = _local(2026, 12, 18, 19, 50)
    allowed = _local(2026, 12, 18, 20, 20)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == _local(2026, 12, 19, 18, 0)


def test_snooze_crossing_window_end_is_honored_once() -> None:
    allowed = _local(2026, 12, 18, 20, 3)
    assert next_reminder_at(
        _local(2026, 12, 18, 19, 58),
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == allowed
    assert next_reminder_at(
        _local(2026, 12, 18, 20, 4),
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == _local(2026, 12, 18, 20, 4)
    assert next_reminder_at(
        _local(2026, 12, 18, 20, 6),
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == _local(2026, 12, 19, 18, 0)


def test_stale_allowed_from_yesterday_is_ignored() -> None:
    now = _local(2026, 12, 18, 18, 30)
    allowed = _local(2026, 12, 17, 18, 45)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == now


def test_allowed_before_window_starts_after_window_beginning() -> None:
    now = _local(2026, 12, 18, 17, 0)
    allowed = _local(2026, 12, 18, 18, 30)
    assert next_reminder_at(
        now,
        start_minutes=18 * 60,
        end_minutes=20 * 60,
        next_allowed_at=allowed,
    ) == _local(2026, 12, 18, 18, 30)
