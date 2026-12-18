# Chess Opening Trainer CLI

A local-first Python CLI for drilling chess openings from FEN-based positions with configurable difficulty.

Players forget what they studied. This tool helps you remember by spacing out reviews of opening positions you care about. It stores everything in a local JSON file — no account, no network, no secrets.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, books, guides, and practical tools (dylanasdale.github.io).

## Features

- Drill opening lines position by position from any FEN
- Configurable difficulty (1 = easiest review spacing, 3 = hardest)
- Local JSON storage (no cloud account required)
- Simple spaced-repetition schedule (correct = longer gap, wrong = sooner)
- Offline automated tests

## Usage

Install requirements:

```bash
python3 -m pip install python-chess
```

Run without arguments to see commands:

```bash
python3 chess_trainer.py --help
```

Add a drill (Sicilian Najdorf, moves in SAN):

```bash
CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py add "Sicilian Najdorf" \
  "rnbqkbnr/pp2pppp/8/2pPp3/8/8/PPP2PPP/RNBQKBNR w KQkq - 0 4" \
  e5 Nf3 Nc3 --difficulty 2
```

List all drills:

```bash
CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py list
```

Review due positions (defaults to 10 per session):

```bash
CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py drill --limit 5
```

Review only a specific difficulty:

```bash
CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py drill --difficulty 1 --limit 10
```

Show review statistics:

```bash
CHESS_OPENINGS_FILE=./openings.json python3 chess_trainer.py stats
```

During a drill, type a SAN move (for example `e4` or `Nf3`), or `quit` to stop and save progress.

## Testing

Run the offline test suite:

```bash
python3 -m pytest
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credits

Created by Asdale Dynamics, LLC (Indiana, formed Oct 2026). Dylan Asdale is a registered nurse turned AI author and founder of Asdale Dynamics, LLC. Learn more at dylanasdale.github.io.
