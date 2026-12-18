#!/usr/bin/env python3
"""Chess opening drill CLI.

Local-first tool for drilling chess openings from FEN-based positions.
Progress (positions, move lines, difficulty, review schedule) is stored
in a local JSON file: $CHESS_OPENINGS_FILE or ./openings.json. No
account, no network, no secrets.

Built by Asdale Dynamics, LLC.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import chess

DEFAULT_FILE = os.environ.get("CHESS_OPENINGS_FILE", "openings.json")

DIFFICULTY_INTERVALS_HOURS = {
    1: {"correct": 24, "wrong": 1},
    2: {"correct": 72, "wrong": 6},
    3: {"correct": 168, "wrong": 24},
}

STARTING_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"


class DrillError(Exception):
    pass


def load_drills(path: str = DEFAULT_FILE) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise DrillError(f"{path}: expected a JSON list of drills")
    return data


def save_drills(drills: list[dict], path: str = DEFAULT_FILE) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(drills, f, indent=2)
        f.write("\n")


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value)


def format_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def interval_hours(difficulty: int, correct: bool) -> int:
    return DIFFICULTY_INTERVALS_HOURS[int(difficulty)]["correct" if correct else "wrong"]


def due_key(drill: dict) -> datetime:
    due = drill.get("next_review")
    if not due:
        return datetime.min.replace(tzinfo=timezone.utc)
    try:
        return parse_iso(due)
    except ValueError:
        return datetime.min.replace(tzinfo=timezone.utc)


def select_next(
    drills: list[dict], difficulty: Optional[int] = None, now: Optional[datetime] = None
) -> Optional[dict]:
    """Select the next drill to review.

    Considers drills whose next_review is at or before `now` (or drills
    never reviewed), optionally filtered by difficulty, and returns the
    longest-overdue one. Returns None when nothing is due.
    """
    if now is None:
        now = now_utc()
    candidates = [
        d
        for d in drills
        if difficulty is None or int(d.get("difficulty", 1)) == int(difficulty)
    ]
    due = [d for d in candidates if due_key(d) <= now]
    if not due:
        return None
    return min(due, key=due_key)


def record_result(drill: dict, correct: bool, now: Optional[datetime] = None) -> dict:
    if now is None:
        now = now_utc()
    drill["times_seen"] = int(drill.get("times_seen", 0)) + 1
    if correct:
        drill["times_correct"] = int(drill.get("times_correct", 0)) + 1
    drill["last_reviewed"] = format_iso(now)
    drill["next_review"] = format_iso(
        now + timedelta(hours=interval_hours(int(drill.get("difficulty", 1)), correct))
    )
    return drill


def new_drill(name: str, fen: str, moves: list[str], difficulty: int) -> dict:
    board = chess.Board(fen)
    san_moves: list[str] = []
    for san in moves:
        move = board.parse_san(san)
        san_moves.append(board.san(move))
        board.push(move)
    return {
        "id": uuid.uuid4().hex[:8],
        "name": name,
        "fen": fen,
        "moves": san_moves,
        "difficulty": int(difficulty),
        "created_at": format_iso(now_utc()),
        "next_review": None,
        "times_seen": 0,
        "times_correct": 0,
    }


def cmd_add(args: argparse.Namespace) -> int:
    drills = load_drills(args.file)
    try:
        chess.Board(args.fen)
    except ValueError as exc:
        print(f"Invalid FEN: {exc}", file=sys.stderr)
        return 1
    if not 1 <= args.difficulty <= 3:
        print("Difficulty must be 1, 2, or 3.", file=sys.stderr)
        return 1
    drill = new_drill(args.name, args.fen, args.moves, args.difficulty)
    drills.append(drill)
    save_drills(drills, args.file)
    print(f"Added drill {drill['id']}: {args.name} ({len(drill['moves'])} moves)")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    drills = load_drills(args.file)
    now = now_utc()
    if not drills:
        print("No drills yet. Add one with: add")
        return 0
    print(f"{'ID':<8} {'Name':<28} {'Dif':<4} {'Due':<20} {'Seen/Corr':<12} FEN")
    print("-" * 100)
    for d in drills:
        due = d.get("next_review") or "now"
        status = "DUE" if due != "now" and parse_iso(due) <= now else ("-" if due == "now" else "ok")
        seen = int(d.get("times_seen", 0))
        corr = int(d.get("times_correct", 0))
        print(
            f"{d.get('id','?'):<8} {d.get('name','?'):<28} "
            f"{d.get('difficulty','?'):<4} {due:<20} {status:<6} {seen}/{corr:<6} {d.get('fen','')}"
        )
    return 0


def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except EOFError:
        print()
        return "quit"


def cmd_drill(args: argparse.Namespace) -> int:
    drills = load_drills(args.file)
    now = now_utc()
    remaining = args.limit
    practiced = 0
    while remaining > 0:
        d = select_next(drills, difficulty=args.difficulty, now=now)
        if d is None:
            print("Nothing due for review.")
            break
        try:
            board = chess.Board(d["fen"])
        except ValueError:
            print(f"Skipping {d.get('id')}: invalid FEN.")
            drills.remove(d)
            save_drills(drills, args.file)
            continue
        moves = d.get("moves", [])
        print(f"\n=== {d.get('name')} (difficulty {d.get('difficulty')}, id {d.get('id')}) ===")
        print(board.unicode())
        correct = True
        for index, expected_san in enumerate(moves, 1):
            expected_move = board.parse_san(expected_san)
            san = ask(f"Move {index}/{len(moves)} > ")
            if san.lower() in {"q", "quit", "exit"}:
                save_drills(drills, args.file)
                print("Progress saved. Bye.")
                return 0
            try:
                move = board.parse_san(san)
            except ValueError as exc:
                print(f"  Invalid move ({exc}). Expected {expected_san}.")
                correct = False
                break
            if move != expected_move:
                print(f"  Wrong. Expected {expected_san}.")
                correct = False
                break
            board.push(move)
            print(f"  OK {expected_san}")
            print(board.unicode())
        record_result(d, correct, now=now)
        save_drills(drills, args.file)
        practiced += 1
        remaining -= 1
        now = now_utc()
        verdict = "correct" if correct else "incorrect"
        print(f"  Result: {verdict}. Next review: {d.get('next_review')}")
    print(f"\nPracticed {practiced} position(s). Progress saved to {args.file}.")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    drills = load_drills(args.file)
    now = now_utc()
    total = len(drills)
    due = sum(1 for d in drills if due_key(d) <= now)
    seen = sum(int(d.get("times_seen", 0)) for d in drills)
    corr = sum(int(d.get("times_correct", 0)) for d in drills)
    rate = (corr / seen * 100) if seen else 0.0
    print(f"Total drills: {total}")
    print(f"Due for review: {due}")
    print(f"Questions answered: {seen}")
    print(f"Correct: {corr} ({rate:.1f}%)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Drill chess openings from local FEN positions.")
    parser.add_argument("--file", default=DEFAULT_FILE, help="Local JSON drill store (default: ./openings.json or $CHESS_OPENINGS_FILE)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new opening drill")
    p_add.add_argument("name", help="Drill name")
    p_add.add_argument("fen", help="Starting FEN position")
    p_add.add_argument("moves", nargs="+", help="Move line in SAN, e.g. e5 Nf3 Nc3")
    p_add.add_argument("--difficulty", type=int, default=2, choices=[1, 2, 3], help="Review difficulty (1=easiest, 3=hardest)")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List all drills")
    p_list.set_defaults(func=cmd_list)

    p_drill = sub.add_parser("drill", help="Review due positions")
    p_drill.add_argument("--difficulty", type=int, choices=[1, 2, 3], help="Only review this difficulty")
    p_drill.add_argument("--limit", type=int, default=10, help="Max positions to review in this session")
    p_drill.set_defaults(func=cmd_drill)

    p_stats = sub.add_parser("stats", help="Show review statistics")
    p_stats.set_defaults(func=cmd_stats)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
