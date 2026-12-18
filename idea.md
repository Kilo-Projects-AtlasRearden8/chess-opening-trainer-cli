Problem: Chess players forget opening lines they studied; e.g., a club player studies the Sicilian Najdorf but forgets the exact move order against 6. Bg5 two weeks later and drifts into an unfamiliar middlegame.
Who: Club and beginner chess players studying openings on their own.
Today: They re-read books or flip through Lichess studies manually, which is slow and easy to skip, so the material never sticks.
Alternatives: Chessable (spaced repetition but paid, web-only, course-bound) and Lichess Opening Trainer (browser-based, requires account, no local JSON drill list); both lack a tiny local CLI for personal FEN-based drill lists.
Why this wins: A free local-first Python CLI that drills FEN-based positions with configurable difficulty and stores progress in local JSON, with no account required and offline tests.
VERDICT: BUILD
