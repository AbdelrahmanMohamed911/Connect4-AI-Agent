import tkinter as tk
from gui.theme import P, darker, mix


class BoardView(tk.Canvas):
    CELL = 46        # size of one grid cell
    PAD = 10         # padding inside the blue frame
    TOP = 34         # free strip above the board where discs start falling
    DISC = 36        # disc diameter

    def __init__(self, master, rows, cols, on_column_click):
        self.rows, self.cols = rows, cols
        self.on_column_click = on_column_click      # function to call when a column is clicked
        # canvas size = grid size + padding (+ the strip above the board)
        w = cols * self.CELL + 2 * self.PAD
        h = self.TOP + rows * self.CELL + 2 * self.PAD
        super().__init__(master, width=w, height=h, bg=P["panel"], highlightthickness=0)
        self._discs = {}              # (row, col) -> (disc_id, ring_id, colour)
        self._interactive = False     # True only during the human's turn
        self._ghost_color = None      # color of the hover preview disc
        self._hover = None            # column the mouse is currently over
        self._animating = False       # True while a disc is falling
        self._anim_id = None          # id of the pending animation frame (so it can be cancelled)
        self._draw_grid()
        # mouse events
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    # ---- geometry -------------------------------------------------------
    # x pixel of the center of a column
    def _cx(self, col):
        return self.PAD + col * self.CELL + self.CELL / 2

    # y pixel of the center of a row
    def _cy(self, row):
        return self.TOP + self.PAD + row * self.CELL + self.CELL / 2

    # mouse x position -> column number (None if the mouse is outside the board)
    def _col_at(self, x):
        c = int((x - self.PAD) // self.CELL)
        return c if 0 <= c < self.cols else None

    # lowest row in a column that has no disc yet (None if the column is full)
    def _lowest_empty(self, col):
        for r in range(self.rows - 1, -1, -1):     # scan from the bottom row up
            if (r, col) not in self._discs:
                return r
        return None

    # ---- drawing --------------------------------------------------------
    # Draw the blue frame and the empty holes (done once).
    def _draw_grid(self):
        w, h = int(self["width"]), int(self["height"])
        self.create_rectangle(2, self.TOP, w - 2, h - 2, fill=P["board"], outline=P["board_edge"], width=3)
        r = self.DISC / 2
        for row in range(self.rows):
            for col in range(self.cols):
                x, y = self._cx(col), self._cy(row)
                # a hole is a dark circle; discs are drawn on top of it later
                self.create_oval(x - r, y - r, x + r, y + r, fill=P["bg"], outline=darker(P["board"], 0.35), width=2)

    def reset(self):
        """Remove all discs and highlights (new game); cancels a running animation."""
        if self._anim_id is not None:
            self.after_cancel(self._anim_id)    # stop the falling disc
            self._anim_id = None
        self._animating = False
        self.delete("disc", "last", "ghost")    # remove everything with these tags
        self._discs = {}
        self._hover = None

    def set_interactive(self, flag, color=None):
        """Enable clicks + hover preview (only on the human's turn)."""
        self._interactive = flag
        self._ghost_color = color
        self._hover = None
        if not flag:
            self.delete("ghost")                # no preview while input is off

    def drop_disc(self, row, col, color, on_done):
        """Animate a disc falling into (row, col); then call on_done()."""
        self._animating = True
        self.delete("ghost")
        x, r = self._cx(col), self.DISC / 2
        # start above the board; vy is the falling speed; target is the y where the disc stops
        y, vy, target = self.TOP / 2, 3.0, self._cy(row)
        # a disc is two shapes: a filled circle and a darker ring inside it
        disc = self.create_oval(x - r, y - r, x + r, y + r, fill=color, outline="", tags="disc")
        ring = self.create_oval(x - r + 5, y - r + 5, x + r - 5, y + r - 5, outline=darker(color), width=3, tags="disc")

        # one animation frame; it schedules the next frame until the disc lands
        def step():
            nonlocal y, vy
            vy += 2.0                       # gravity: fall faster every frame
            dy = min(vy, target - y)        # never go past the target row
            self.move(disc, 0, dy)
            self.move(ring, 0, dy)
            y += dy
            if y >= target - 0.5:           # landed
                self._anim_id = None
                self._animating = False
                self._discs[(row, col)] = (disc, ring, color)    # remember the disc
                on_done()                   # tell the caller the move is finished
            else:
                self._anim_id = self.after(14, step)             # next frame in 14 ms

        step()

    def set_last_move(self, row, col):
        """Teal ring around the most recent disc."""
        self.delete("last")                 # remove the previous ring
        r = self.DISC / 2 + 3
        x, y = self._cx(col), self._cy(row)
        self.create_oval(x - r, y - r, x + r, y + r, outline=P["accent"], width=3, tags="last")

    def highlight_fours(self, cells):
        """White ring on every disc that belongs to a connect-four."""
        for (row, col), (_, ring, color) in self._discs.items():
            on = (row, col) in cells        # is this disc part of a four?
            self.itemconfig(ring, outline="#ffffff" if on else darker(color), width=4 if on else 3)

    # ---- mouse ----------------------------------------------------------
    # Mouse moved: show a faint preview disc where the disc would land.
    def _on_motion(self, e):
        if not self._interactive or self._animating:
            return
        col = self._col_at(e.x)
        if col == self._hover:              # still the same column: nothing to redraw
            return
        self._hover = col
        self.delete("ghost")
        if col is None:
            return
        row = self._lowest_empty(col)
        if row is None:                     # column is full
            return
        r, x, y = self.DISC / 2, self._cx(col), self._cy(row)
        self.create_oval(x - r, y - r, x + r, y + r, outline="", tags="ghost",
                         fill=mix(P["bg"], self._ghost_color, 0.45))    # a faded version of the player's color

    # Mouse left the board: remove the preview.
    def _on_leave(self, _e):
        self._hover = None
        self.delete("ghost")

    # Mouse clicked: turn the click position into a column and tell the controller.
    def _on_click(self, e):
        if not self._interactive or self._animating:
            return
        col = self._col_at(e.x)
        if col is not None:
            self.on_column_click(col)