"""Four metric tiles: nodes expanded, time, pruned siblings, chosen column."""
import tkinter as tk
from gui.theme import P, FONT_SMALL, FONT_BIG


class StatsPanel(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=P["bg"])
        self._values = {}
        for i, (key, title) in enumerate([("nodes", "Nodes expanded"), ("time", "Time (ms)"),
                                          ("pruned", "Nodes pruned"), ("col", "Chosen column")]):
            tile = tk.Frame(self, bg=P["panel"], highlightbackground=P["border"], highlightthickness=1)
            tile.grid(row=i // 2, column=i % 2, sticky="nsew", padx=3, pady=3)
            tk.Label(tile, text=title, font=FONT_SMALL, fg=P["muted"], bg=P["panel"]).pack(anchor="w", padx=10, pady=(8, 0))
            lab = tk.Label(tile, text="-", font=FONT_BIG, fg=P["text"], bg=P["panel"])
            lab.pack(anchor="w", padx=10, pady=(0, 8))
            self._values[key] = lab
        self.columnconfigure((0, 1), weight=1)

    def reset(self):
        for lab in self._values.values():
            lab.config(text="-")

    def update_stats(self, stats, chosen_col):
        """stats: SearchStats (nodes_expanded, nodes_pruned, elapsed_seconds)."""
        self._values["nodes"].config(text=f"{stats.nodes_expanded:,}")
        self._values["time"].config(text=f"{stats.elapsed_seconds * 1000:.0f}")
        self._values["pruned"].config(text=f"{stats.nodes_pruned:,}")
        self._values["col"].config(text=str(chosen_col))
