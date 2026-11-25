import queue        # thread-safe mailbox: the search thread sends its result to the main thread
import threading    # run the computer's search in the background
import time
import tkinter as tk
import traceback

from game.game import Game
from game.board_utils import EMPTY, ROWS, COLS
from game_search.heuristic import heuristic
from game_search.minimax import AlphaBetaSearch
from game_search.stats import SearchStats
from game_search.tree_printer import format_tree
from game_search.heuristic import heuristic_breakdown

from gui.board_view import BoardView
from gui.controls import ControlsBar
from gui.fours import find_fours
from gui.heuristic_panel import HeuristicPanel
from gui.stats_panel import StatsPanel
from gui.theme import P, PLAYER_COLORS, PLAYER_NAMES, FONT, FONT_BOLD, make_panel
from gui.tree_view import TreeView

PRINT_TREE_TO_CONSOLE = True   # if True, prints the last minimax tree to the console
CONSOLE_TREE_DEPTH = None      # None prints the whole tree, otherwise limit to this depth
PRINT_LEAF_BOARDS = True       # True prints the board under every leaf
PREVIEW_TREE_DEPTH = 2         # depth of the text preview inside the window


class Connect4App(tk.Tk):
    def __init__(self):
        super().__init__()
        # window settings
        self.title("Connect 4")
        self.configure(bg=P["bg"])
        self.minsize(800, 760)
        # game data
        self.game = Game()                    # the rules (no board inside)
        self.state = None                     # current board + whose turn + four-counts
        self.K = 4                            # search depth (replaced when a game starts)
        self.human, self.comp = "r", "y"      # player symbols (replaced when a game starts)
        self._epoch = 0                       # incremented on New game so stale search results are ignored
        self._busy = False                    # True if the computer is thinking or a disc is dropping, else False
        self._over = False                    # True if the game is over, else False
        self._results = queue.Queue()         # queue for results from the computer search thread
        # set up
        self._build()                         # create the panels
        self.start_new_game()                 # start the first game
        self.after(40, self._poll)            # begin checking the queue for search results

    # ---- layout ---------------------------------------------------------
    # create all the panels and place them in a grid
    def _build(self):
        pad = 12
        # top bar: K, colors, first move, New game
        self.controls = ControlsBar(self, self.start_new_game)
        self.controls.grid(row=0, column=0, columnspan=2, sticky="ew", padx=pad, pady=(pad, 6))

        # left: the board and the two scores under it
        outer, body = make_panel(self, "Board")
        outer.grid(row=1, column=0, sticky="nsew", padx=(pad, 6), pady=6)
        self.board = BoardView(body, ROWS, COLS, self.on_column_click)
        self.board.pack()
        scores = tk.Frame(body, bg=P["panel"])
        scores.pack(fill="x", pady=(8, 0))
        self._score_h = self._score_label(scores, "left")
        self._score_c = self._score_label(scores, "right")

        # right: search statistics and the heuristic gauge
        right = tk.Frame(self, bg=P["bg"])
        right.grid(row=1, column=1, sticky="nsew", padx=(6, pad), pady=6)
        self.stats = StatsPanel(right)
        self.stats.pack(fill="x")
        houter, hbody = make_panel(right, "Heuristic of this board")
        houter.pack(fill="both", expand=True, pady=(6, 0))
        self.heur = HeuristicPanel(hbody)
        self.heur.pack(fill="x")

        # bottom: the minimax tree
        touter, tbody = make_panel(self, "Minimax tree, last turn")
        touter.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=pad, pady=(6, pad))
        self.tree = TreeView(tbody, COLS)
        self.tree.pack(fill="both", expand=True)

        # let the right column and the tree row stretch when the window is resized
        self.columnconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

    # Make a colored dot + a text label for one player's score; return both so they can be updated.
    def _score_label(self, parent, side):
        frame = tk.Frame(parent, bg=P["panel"])
        frame.pack(side=side, expand=True)
        dot = tk.Label(frame, text="\u25cf", font=FONT_BOLD, bg=P["panel"])
        dot.pack(side="left")
        text = tk.Label(frame, text="", font=FONT, fg=P["text"], bg=P["panel"])
        text.pack(side="left", padx=4)
        return dot, text

    # ---- game flow ------------------------------------------------------
    # Reset everything and start a fresh game with the settings in the top bar.
    def start_new_game(self):
        self._epoch += 1                                   # old search results become invalid
        self.K = self.controls.get_k()                     # read the settings
        self.human = self.controls.human_color()
        self.comp = "y" if self.human == "r" else "r"      # the computer gets the other color
        first = self.human if self.controls.human_first() else self.comp
        self.state = self.game.initial_state(first)        # empty board
        self._busy = self._over = False

        # colors for the two players, then reset every panel
        hc, cc = PLAYER_COLORS[self.human], PLAYER_COLORS[self.comp]
        self.board.reset()
        self.stats.reset()
        self.tree.set_context(self.game, self.human, self.comp, hc, cc)
        self.tree.clear()
        self.heur.set_colors(hc, cc)
        self._score_h[0].config(fg=hc)
        self._score_c[0].config(fg=cc)
        self._refresh_scores()
        self._refresh_heuristic()
        self._next_turn()

    # Decide what happens next: game over, computer's turn, or wait for the human.
    def _next_turn(self):
        if self.game.is_terminal(self.state):
            return self._end_game()
        if self.state.turn == self.comp:
            self._start_search()
        else:
            self._busy = False
            self.board.set_interactive(True, PLAYER_COLORS[self.human])   # allow clicks again
            self.controls.set_status(f"Your turn", PLAYER_COLORS[self.human])

    # Called by the board when the human clicks a column.
    def on_column_click(self, col):
        # ignore the click if it isn't allowed right now
        if self._busy or self._over or self.state.turn != self.human:
            return
        if col not in self.game.actions(self.state):    # column is full
            return
        self._play(col)

    def _play(self, col):
        # apply a move for whoever is to move: animate, then update everything
        self._busy = True
        self.board.set_interactive(False)
        player = self.state.turn
        # lowest empty row in this column (scan from the bottom up)
        row = next(r for r in range(ROWS - 1, -1, -1) if self.state.board[r][col] == EMPTY)
        new_state = self.game.result(self.state, col)   # a new state; the old one is unchanged
        # drop the disc, and run _after_move once the animation has finished
        self.board.drop_disc(row, col, PLAYER_COLORS[player], lambda: self._after_move(new_state, row, col))

    # Runs after the disc has landed: commit the new state and refresh the screen.
    def _after_move(self, new_state, row, col):
        self.state = new_state
        self.board.set_last_move(row, col)                              # teal ring on the new disc
        self.board.highlight_fours(find_fours(new_state.board, EMPTY))  # white ring on connected fours
        self._refresh_scores()
        self._refresh_heuristic()
        self._next_turn()

    # The board is full: lock the board and show who won (more fours wins).
    def _end_game(self):
        self._over = self._busy = True
        self.board.set_interactive(False)
        h, c = self._fours(self.human), self._fours(self.comp)
        if h > c:
            self.controls.set_status(f"Board full \u2014 you win {h} : {c}", PLAYER_COLORS[self.human])
        elif c > h:
            self.controls.set_status(f"Board full \u2014 computer wins {c} : {h}", PLAYER_COLORS[self.comp])
        else:
            self.controls.set_status(f"Board full \u2014 draw {h} : {c}", "#a78bfa")

    # ---- computer search (worker thread, result delivered through a queue) ----
    # Start the search in a background thread so the window doesn't freeze.
    def _start_search(self):
        self._busy = True
        self.board.set_interactive(False)
        self.controls.set_status(f"Computer thinking\u2026 K={self.K}", PLAYER_COLORS[self.comp])
        # copy what the thread needs now, in case the settings change while it runs
        epoch, state, K = self._epoch, self.state, self.K

        # this function runs in the background thread
        def work():
            stats = SearchStats()
            t0 = time.perf_counter()
            try:
                move, root = AlphaBetaSearch(self.game, K, stats).search(state)
            except Exception:
                self._results.put((epoch, "error", traceback.format_exc()))   # report the error
                return
            stats.elapsed_seconds = time.perf_counter() - t0
            self._results.put((epoch, "ok", state, move, root, stats))        # send the result back

        threading.Thread(target=work, daemon=True).start()

    # Runs every 40 ms on the main thread: check if the search thread has sent a result.
    def _poll(self):
        try:
            while True:
                msg = self._results.get_nowait()   # returns right away; raises queue.Empty if nothing is waiting
                if msg[0] != self._epoch:
                    continue                       # result of a game that was restarted
                if msg[1] == "error":
                    print(msg[2])
                    self.controls.set_status("Search error - see console", "#ef4444")
                    continue
                _, _, state, move, root, stats = msg
                self._show_search(state, move, root, stats)   # show stats and tree
                self._play(move)                              # drop the computer's disc
        except queue.Empty:
            pass                                   # nothing to do this time
        self.after(40, self._poll)                 # check again in 40 ms

    # Show the result of a search: stats tiles, tree drawing, preview text and console print.
    def _show_search(self, state, move, root, stats):
        self.stats.update_stats(stats, move)
        self.tree.show(root, state, move, self.K)
        self.tree.set_text(format_tree(root, PREVIEW_TREE_DEPTH, move))
        if PRINT_TREE_TO_CONSOLE:
            print(f"\n=== Computer turn (K={self.K}) - chosen column {move} ===")
            print(format_tree(root, CONSOLE_TREE_DEPTH, move, PRINT_LEAF_BOARDS))
            print(f"nodes expanded={stats.nodes_expanded}  pruned={stats.nodes_pruned}  "
                  f"time={stats.elapsed_seconds * 1000:.1f} ms")

    # ---- refresh helpers ------------------------------------------------
    # Number of connected fours for "r" or "y".
    def _fours(self, player):
        return self.state.fours_r if player == "r" else self.state.fours_y

    # Update the "You" and "Computer" score labels.
    def _refresh_scores(self):
        self._score_h[1].config(text=f"You  {self._fours(self.human)}")
        self._score_c[1].config(text=f"Computer  {self._fours(self.comp)}")

    # Evaluate the current board for the gauge (display only; the search has its own calls).
    def _refresh_heuristic(self):
        total = breakdown = None
        try:
            total = heuristic(self.game, self.state, self.comp)
            if heuristic_breakdown is not None:
                breakdown = heuristic_breakdown(self.game, self.state, self.comp)
                if isinstance(breakdown, dict) and "total" in breakdown:
                    total = breakdown["total"]
        except Exception:
            traceback.print_exc()    # a heuristic bug is printed instead of crashing the window
        self.heur.update_values(total, breakdown if isinstance(breakdown, dict) else None)


# Entry point: create the window and start Tk's event loop.
def main():
    Connect4App().mainloop()