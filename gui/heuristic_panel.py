"""Heuristic value of the current board: gauge + optional term breakdown."""
import math
import tkinter as tk
from gui.theme import P, FONT, FONT_BOLD, FONT_SMALL


class HeuristicPanel(tk.Frame):
    SCALE = 80   # |value| around this saturates the gauge (tune to your heuristic)

    def __init__(self, master):
        super().__init__(master, bg=P["panel"])
        self._human_c = P["slate"]
        self._comp_c = P["slate"]
        self._total = None
        self._gauge = tk.Canvas(self, height=12, bg=P["panel"], highlightthickness=0)
        self._gauge.pack(fill="x", pady=(2, 0))
        self._gauge.bind("<Configure>", lambda e: self._draw_gauge())
        ends = tk.Frame(self, bg=P["panel"])
        ends.pack(fill="x", pady=(2, 6))
        tk.Label(ends, text="Human near win", font=FONT_SMALL, fg=P["muted"], bg=P["panel"]).pack(side="left")
        tk.Label(ends, text="Computer near win", font=FONT_SMALL, fg=P["muted"], bg=P["panel"]).pack(side="right")
        self._rows = tk.Frame(self, bg=P["panel"])
        self._rows.pack(fill="x")

    def set_colors(self, human_color, comp_color):
        self._human_c, self._comp_c = human_color, comp_color
        self._draw_gauge()

    def update_values(self, total, breakdown=None):
        """total: heuristic value from the computer's view (None if unavailable).
        breakdown: optional dict {term_name: weighted_value}; a 'total' key is ignored."""
        self._total = total
        self._draw_gauge()
        for w in self._rows.winfo_children():
            w.destroy()
        for name, val in (breakdown or {}).items():
            if name != "total":
                self._row(name, val)
        tk.Frame(self._rows, bg=P["border"], height=1).pack(fill="x", pady=(4, 4))
        self._row("H(board)", total, accent=True)

    def _row(self, name, value, accent=False):
        r = tk.Frame(self._rows, bg=P["panel"])
        r.pack(fill="x", pady=1)
        tk.Label(r, text=name, font=FONT, fg=P["text"] if accent else P["muted"], bg=P["panel"]).pack(side="left")
        txt = "n/a" if value is None else (f"{value:+g}" if not accent else f"{value:g}")
        tk.Label(r, text=txt, font=FONT_BOLD, fg=P["accent"] if accent else P["text"], bg=P["panel"]).pack(side="right")

    def _draw_gauge(self):
        g = self._gauge
        g.delete("all")
        w = max(g.winfo_width(), 50)
        g.create_rectangle(0, 2, w / 2, 10, fill=self._human_c, outline="")
        g.create_rectangle(w / 2, 2, w, 10, fill=self._comp_c, outline="")
        x = w / 2 if self._total is None else w / 2 + (w / 2 - 3) * math.tanh(self._total / self.SCALE)
        g.create_rectangle(x - 2, 0, x + 2, 12, fill="#ffffff", outline="")
