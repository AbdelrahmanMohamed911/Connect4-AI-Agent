"""Dark palette, fonts and small helpers shared by every GUI widget."""
import tkinter as tk

P = {
    "bg": "#12141a", "panel": "#1a1d26", "border": "#2a2e3a", "button": "#2a2e3a",
    "button_hover": "#343948", "text": "#e6e8ee", "muted": "#8b90a0", "faint": "#5d6273",
    "accent": "#2dd4bf", "board": "#1e40af", "board_edge": "#2d53c9", "slate": "#64748b",
}
PLAYER_COLORS = {"r": "#ef4444", "y": "#fbbf24"}   # disc colours
ON_COLOR = {"r": "#ffffff", "y": "#2b2108"}        # readable text on those colours
PLAYER_NAMES = {"r": "Red", "y": "Yellow"}

FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_SMALL = ("Segoe UI", 9)
FONT_TITLE = ("Segoe UI", 13, "bold")
FONT_BIG = ("Segoe UI", 18, "bold")
FONT_MONO = ("Consolas", 10)
FONT_MONO_SMALL = ("Consolas", 9)


def mix(c1, c2, t):
    """Blend two #rrggbb colours: t=0 -> c1, t=1 -> c2."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def darker(color, t=0.3):
    """Shade a colour towards black (used for the ring inside each disc)."""
    return mix(color, "#000000", t)


def make_panel(master, title, hint=""):
    """Bordered panel with a header (title left, tk widget name right).
    Returns (outer_frame, body_frame); put your content in body_frame."""
    outer = tk.Frame(master, bg=P["panel"], highlightbackground=P["border"], highlightthickness=1)
    head = tk.Frame(outer, bg=P["panel"])
    head.pack(fill="x", padx=12, pady=(8, 0))
    tk.Label(head, text=title.upper(), font=FONT_SMALL, fg=P["muted"], bg=P["panel"]).pack(side="left")
    tk.Label(head, text=hint, font=FONT_MONO_SMALL, fg=P["faint"], bg=P["panel"]).pack(side="right")
    body = tk.Frame(outer, bg=P["panel"])
    body.pack(fill="both", expand=True, padx=12, pady=8)
    return outer, body


def flat_button(master, text, command):
    """Flat dark button with a hover colour."""
    b = tk.Button(master, text=text, command=command, font=FONT, bg=P["button"], fg=P["text"],
                  activebackground=P["button_hover"], activeforeground=P["text"], relief="flat",
                  bd=0, padx=14, pady=6, cursor="hand2", highlightthickness=0)
    b.bind("<Enter>", lambda e: b.config(bg=P["button_hover"]))
    b.bind("<Leave>", lambda e: b.config(bg=P["button"]))
    return b
