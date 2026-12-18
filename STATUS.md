STATUS
======

What was built
--------------
A local-first Python CLI for drilling chess openings from FEN-based positions with configurable difficulty.

Files:
- chess_trainer.py — CLI: add, list, drill, stats commands. Local JSON store ($CHESS_OPENINGS_FILE or ./openings.json). Spaced repetition by difficulty (1/2/3). No network, no account, no secrets.
- tests/test_selection.py — pytest suite covering selection logic (due ordering, never-reviewed first, difficulty filtering, longest-overdue first, record_result scheduling for correct/wrong, difficulty intervals).
- LICENSE — MIT, "Copyright (c) 2026 Asdale Dynamics, LLC".
- README.md — Usage section with copy-paste commands, credits Asdale Dynamics, LLC.
- idea.md — problem/who/today/alternatives/why this wins/VERDICT: BUILD.

How to run it
-------------
1. python3 -m pip install python-chess
2. CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py add "Name" "FEN" move1 move2 --difficulty 2
3. CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py drill --limit 5
4. CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py stats
5. CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py list

Verification results
--------------------
- python3 -m pytest : 9 passed
- python3 chess_trainer.py add/list/drill/stats smoke test: runs offline; stores to local JSON; quit saves progress.
- python3 --version : 3.13.5
- python-chess : 1.11.2
- pytest : 9.1.1

Known gaps
----------
- Interactive drill requires a TTY (input()); not suitable for CI piping.
- No packaged entry point or setup.py/pyproject.toml; run as a script.
- Spaced-repetition intervals are fixed per difficulty, not user-tunable.
- No GUI; CLI only.
