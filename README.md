# Connect 4 AI Agent

A Python desktop application implementing a **Connect 4 AI agent** using depth-limited **Minimax with Alpha-Beta pruning**, a multi-term heuristic evaluator, and an interactive **Tkinter GUI** with live search-tree visualization. Built purely with the Python standard library—no external dependencies required.

Unlike standard first-to-four Connect 4, this implementation plays **until the board is full**: every completed four-in-a-row scores a point, and the player with the highest total differential (`your fours − opponent fours`) wins.

## Features

- **Alpha-Beta Minimax Search**: Depth-limited adversarial search (`K`) with full pruning diagnostics (`nodes expanded`, `nodes pruned`, `leaves evaluated`, elapsed time) and complete search-tree recording.
- **Composite Heuristic Function**:
  - Completed fours (`±160` per four)
  - Playable 3-in-a-row threats weighted by turn (`45` to move, `22` waiting)
  - Floating 3-in-a-row threats with odd/even row **parity** awareness (`14` favorable, `6` unfavorable)
  - Open 2-in-a-row windows (`4`)
  - Center-biased column weights (`[0, 1, 2, 4, 2, 1, 0]` for 7 columns)
- **Incremental State Scoring**: Immutable board states track running four-counts by checking only the 4-cell windows intersecting the last placed disc, while caching all 69 board windows once.
- **Interactive Desktop GUI**:
  - Configurable search depth (`K`), player color, and first move
  - Smooth animated disc drops, hover previews, last-move indicator, and highlighted connected fours
  - Background worker thread (`threading` + `queue.Queue`) with stale-result guards so the UI stays responsive during deep searches
  - Real-time **heuristic gauge** with term-by-term score breakdown
  - Zoomable **Minimax tree viewer** (3 plies at a time) displaying `[α, β]` bounds, principal variation, pruned branches, hover details, and an expandable console-style preview
- **Built-in Benchmark CLI**: Compares Alpha-Beta pruning directly against unpruned Minimax on node count, runtime, and value equivalence.

## Project Structure

```text
Connect4-AI-Agent/
├── run_gui.py              # Launch the Tkinter GUI
├── benchmark.py            # Plain Minimax vs. Alpha-Beta benchmark CLI
├── game/
│   ├── board_utils.py      # Board constants & cached 4-cell windows
│   ├── state.py            # Immutable game state (board, turn, four counts)
│   ├── scoring.py          # Incremental & full-board connected-four counters
│   └── game.py             # Game rules, legal moves, transitions, utility
├── game_search/
│   ├── minimax.py          # Alpha-Beta Minimax search
│   ├── heuristic.py        # Multi-term evaluation & breakdown
│   ├── stats.py            # Search performance metrics
│   ├── tree_node.py        # Search tree node representation
│   └── tree_printer.py     # ASCII formatter for trees & leaf boards
└── gui/
    ├── app.py              # Main window, game loop, background search
    ├── board_view.py       # Canvas board with drop animation & highlights
    ├── controls.py         # Depth, color, first-move & status bar
    ├── stats_panel.py      # Live search metric tiles
    ├── heuristic_panel.py  # Evaluation gauge & breakdown rows
    ├── tree_view.py        # Interactive zoomable tree canvas
    ├── fours.py            # Connected-four cell detector for highlighting
    └── theme.py            # Dark-mode palette & shared UI helpers
```

## Getting Started

Requires **Python 3.x** (with `tkinter` enabled; included by default on most Python installations).

```bash
# Run the interactive GUI
python3 run_gui.py

# Run the Minimax vs. Alpha-Beta benchmark (optional flags: --max-k, --max-plain)
python3 benchmark.py --max-k 6 --max-plain 6
```

> **Note:** Console tree printing is enabled by default in [gui/app.py](gui/app.py) (`PRINT_TREE_TO_CONSOLE = True`). Set it to `False` or adjust `CONSOLE_TREE_DEPTH` / `PRINT_LEAF_BOARDS` if you prefer quieter output at higher search depths.

## Benchmark Snapshot

Sample results from `benchmark.py` verifying identical root evaluations between plain Minimax and Alpha-Beta pruning:

| Position | Depth (`K`) | Plain Nodes | Alpha-Beta Nodes | Reduction | Plain Time | Alpha-Beta Time |
| --- | :---: | ---: | ---: | ---: | ---: | ---: |
| Empty board | 6 | 137,257 | 18,813 | **86.3%** | 5.758 s | 0.696 s |
| Mid-game (8 discs) | 6 | 137,141 | 1,931 | **98.6%** | 6.046 s | 0.078 s |

*(Timings vary by hardware and Python version.)*
