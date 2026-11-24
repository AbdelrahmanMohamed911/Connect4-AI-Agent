"""Top bar: title, status chip, depth K, colour / first-move choice, New game."""
import tkinter as tk
from gui.theme import P, PLAYER_COLORS, FONT, FONT_BOLD, FONT_TITLE, FONT_SMALL, flat_button


class ControlsBar(tk.Frame):
    MIN_K, MAX_K, DEFAULT_K = 1, 7, 4

    def __init__(self, master, on_new_game):
        super().__init__(master, bg=P["panel"], highlightbackground=P["border"], highlightthickness=1)
        top = tk.Frame(self, bg=P["panel"])
        top.pack(fill="x", padx=14, pady=(10, 4))
        tk.Label(top, text="\u25ce", font=FONT_TITLE, fg=P["accent"], bg=P["panel"]).pack(side="left")
        tk.Label(top, text=" Connect 4 vs minimax", font=FONT_TITLE, fg=P["text"], bg=P["panel"]).pack(side="left")

        chip = tk.Frame(top, bg=P["bg"])
        chip.pack(side="left", padx=14)
        self._dot = tk.Canvas(chip, width=12, height=12, bg=P["bg"], highlightthickness=0)
        self._dot.pack(side="left", padx=(10, 4), pady=4)
        self._dot_id = self._dot.create_oval(2, 2, 10, 10, fill=P["accent"], outline="")
        self._status = tk.Label(chip, text="", font=FONT_SMALL, fg=P["text"], bg=P["bg"])
        self._status.pack(side="left", padx=(0, 10))

        flat_button(top, "\u21bb  New game", on_new_game).pack(side="right")
        tk.Label(top, text="settings apply on New game", font=FONT_SMALL, fg=P["faint"], bg=P["panel"]).pack(side="right", padx=10)

        row = tk.Frame(self, bg=P["panel"])
        row.pack(fill="x", padx=14, pady=(2, 10))
        tk.Label(row, text="Depth K", font=FONT, fg=P["muted"], bg=P["panel"]).pack(side="left")
        self._k = tk.IntVar(value=self.DEFAULT_K)
        tk.Scale(row, from_=self.MIN_K, to=self.MAX_K, orient="horizontal", variable=self._k, showvalue=False,
                 length=130, width=14, sliderlength=18, bg=P["muted"], troughcolor=P["button"], highlightthickness=0, bd=0,
                 sliderrelief="flat", activebackground=P["accent"], fg=P["text"]).pack(side="left", padx=(8, 4))
        tk.Label(row, textvariable=self._k, font=FONT_BOLD, fg=P["text"], bg=P["panel"], width=2).pack(side="left")

        self._human = tk.StringVar(value="r")
        self._first = tk.StringVar(value="human")
        self._radio(row, "You play", self._human, [("Red", "r"), ("Yellow", "y")])
        self._radio(row, "First move", self._first, [("You", "human"), ("Computer", "computer")])

    def _radio(self, parent, label, var, options):
        tk.Label(parent, text=label, font=FONT, fg=P["muted"], bg=P["panel"]).pack(side="left", padx=(22, 6))
        for text, value in options:
            tk.Radiobutton(parent, text=text, variable=var, value=value, font=FONT, fg=P["text"], bg=P["panel"],
                           selectcolor=P["bg"], activebackground=P["panel"], activeforeground=P["text"],
                           highlightthickness=0, bd=0).pack(side="left")

    def get_k(self):
        return self._k.get()

    def human_color(self):
        """'r' or 'y' - the colour the human plays."""
        return self._human.get()

    def human_first(self):
        return self._first.get() == "human"

    def set_status(self, text, color):
        self._status.config(text=text)
        self._dot.itemconfig(self._dot_id, fill=color)
