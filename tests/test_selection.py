"""Tests for the drill selection logic in chess_trainer.py."""

import os
import sys
from datetime import datetime, timedelta, timezone

import chess  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import chess_trainer as ct  # noqa: E402


def make_drill(drill_id, next_review=None, difficulty=1, times_seen=0):
    return {
        "id": drill_id,
        "name": drill_id,
        "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        "moves": ["e4"],
        "difficulty": difficulty,
        "next_review": next_review,
        "times_seen": times_seen,
        "times_correct": 0,
    }


def iso(dt):
    return ct.format_iso(dt)


def test_never_reviewed_selected_before_reviewed():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drills = [
        make_drill("reviewed", next_review=iso(now - timedelta(days=1))),
        make_drill("fresh", next_review=None),
    ]
    chosen = ct.select_next(drills, now=now)
    assert chosen is not None
    assert chosen["id"] == "fresh"


def test_nothing_due_returns_none():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drills = [make_drill("far", next_review=iso(now + timedelta(days=30)))]
    assert ct.select_next(drills, now=now) is None


def test_longest_overdue_selected_first():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drills = [
        make_drill("recent", next_review=iso(now - timedelta(hours=1))),
        make_drill("old", next_review=iso(now - timedelta(days=7))),
    ]
    chosen = ct.select_next(drills, now=now)
    assert chosen is not None
    assert chosen["id"] == "old"


def test_difficulty_filter_excludes_other_difficulties():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drills = [
        make_drill("easy", next_review=None, difficulty=1),
        make_drill("hard", next_review=None, difficulty=3),
    ]
    chosen = ct.select_next(drills, difficulty=3, now=now)
    assert chosen is not None
    assert chosen["id"] == "hard"


def test_record_result_schedules_future_review():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drill = make_drill("x", difficulty=2)
    updated = ct.record_result(dict(drill), correct=True, now=now)
    next_review = ct.parse_iso(updated["next_review"])
    assert next_review == now + timedelta(hours=72)
    assert updated["times_seen"] == 1
    assert updated["times_correct"] == 1


def test_wrong_answer_gets_shorter_interval():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drill = make_drill("x", difficulty=2)
    updated = ct.record_result(dict(drill), correct=False, now=now)
    next_review = ct.parse_iso(updated["next_review"])
    assert next_review == now + timedelta(hours=6)
    assert updated["times_correct"] == 0


def test_difficulty_1_correct_interval_is_24_hours():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drill = make_drill("x", difficulty=1)
    updated = ct.record_result(dict(drill), correct=True, now=now)
    next_review = ct.parse_iso(updated["next_review"])
    assert next_review == now + timedelta(hours=24)


def test_select_next_is_deterministic_with_equal_due_times():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    drills = [
        make_drill("a", next_review=iso(now - timedelta(hours=2))),
        make_drill("b", next_review=iso(now - timedelta(hours=2))),
    ]
    first = ct.select_next(drills, now=now)
    second = ct.select_next(drills, now=now)
    assert first is not None
    assert second is not None
    assert first["id"] == second["id"]


def test_valid_starting_fen_is_accepted():
    board = chess.Board(ct.STARTING_FEN)
    assert board.is_valid()
