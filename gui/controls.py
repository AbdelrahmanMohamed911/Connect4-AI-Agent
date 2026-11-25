"""Top bar: title, status chip, depth K, colour / first-move choice, New game."""
import tkinter as tk
from gui.theme import P, PLAYER_COLORS, FONT, FONT_BOLD, FONT_TITLE, FONT_SMALL, flat_button


class ControlsBar(tk.Frame):
    MIN_K, MAX_K, DEFAULT_K = 1, 10**6, 4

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
        self._k = tk.StringVar(value=str(self.DEFAULT_K))
        self._k_entry = tk.Spinbox(
            row, from_=self.MIN_K, to=self.MAX_K, textvariable=self._k, width=5, font=FONT_BOLD,
            justify="center", bg=P["bg"], fg=P["text"], insertbackground=P["text"],
            buttonbackground=P["button"], relief="flat", highlightthickness=1,
            highlightbackground=P["border"], highlightcolor=P["accent"])
        self._k_entry.pack(side="left", padx=(8, 4))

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
        try:
            k = int(self._k.get())
        except ValueError:
            k = self.DEFAULT_K
        k = max(self.MIN_K, k)
        self._k.set(str(k))          # show the value that is actually used
        return k

    def human_color(self):
        """'r' or 'y' - the colour the human plays."""
        return self._human.get()

    def human_first(self):
        return self._first.get() == "human"

    def set_status(self, text, color):
        self._status.config(text=text)
        self._dot.itemconfig(self._dot_id, fill=color)
