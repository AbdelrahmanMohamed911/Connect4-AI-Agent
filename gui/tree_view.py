"""Minimax tree: node-link drawing (3 levels at a time) with hover details,
click-to-zoom navigation and a text preview."""
import tkinter as tk
from game_search.tree_printer import fmt
from gui.theme import P, ON_COLOR, FONT_SMALL, FONT_MONO_SMALL


LOCAL = "#a78bfa"   # best reply inside a zoomed branch that is NOT the chosen line


# Draws the search tree the computer built, three levels at a time.
# Click a node to zoom in; Back and Root undo the zooming.
class TreeView(tk.Frame):
    # layout numbers (in pixels)
    HEIGHT = 190
    Y = (24, 88, 160)         # y of focus node / level 1 / level 2
    R = 15                    # circle radius for the focus node and level 1

    # Build the navigation row, the drawing canvas, the info line, the legend and the text preview.
    def __init__(self, master, cols):
        super().__init__(master, bg=P["panel"])
        self.cols = cols
        # the root of the search tree, the board it started from, and the Game (rules)
        self._root = self._state = self._game = None
        # search depth (only used for the breadcrumb text)
        self._k = None
        self._path = []       # nodes from the root down to the node being viewed
        self._steps = []      # path lengths before each zoom, so Back undoes one zoom
        # counter that gives every drawn node its own tag
        self._tagn = 0
        self._pv = set()      # ids of the nodes on the chosen line (root -> best reply -> ...)
        # disc colors of the two players (filled in by set_context)
        self._colors = {"human": P["slate"], "comp": P["slate"], "comp_key": "y"}

        # ---- navigation row: Back, Root and the breadcrumb ----
        nav = tk.Frame(self, bg=P["panel"])
        nav.pack(fill="x", pady=(0, 4))
        self._back = self._nav_button(nav, "\u25c2 Back", self._go_back)
        self._home = self._nav_button(nav, "\u2302 Root", self._go_root)
        self._crumb = tk.Label(nav, text="", font=FONT_MONO_SMALL, fg=P["muted"], bg=P["panel"], anchor="w")
        self._crumb.pack(side="left", fill="x", expand=True, padx=8)

        # the drawing area; it redraws itself whenever it is resized
        self.canvas = tk.Canvas(self, height=self.HEIGHT, bg=P["panel"], highlightthickness=0)
        self.canvas.pack(fill="x")
        self.canvas.bind("<Configure>", lambda e: self._redraw())
        # line under the drawing that shows details of the node under the mouse
        self.info = tk.Label(self, text="", font=FONT_MONO_SMALL, fg=P["muted"], bg=P["panel"], anchor="w")
        self.info.pack(fill="x", pady=(2, 0))
        # color legend (filled in by set_context)
        self.legend = tk.Frame(self, bg=P["panel"])
        self.legend.pack(fill="x", pady=(2, 4))
        # button that shows / hides the text preview
        self._toggle = tk.Button(self, text="\u25b8 Console output preview", font=FONT_SMALL, fg=P["muted"],
                                 bg=P["panel"], activebackground=P["panel"], activeforeground=P["text"],
                                 relief="flat", bd=0, anchor="w", cursor="hand2", highlightthickness=0,
                                 command=self._toggle_text)
        self._toggle.pack(fill="x")
        # the text preview: a read-only text box with a scrollbar
        self._text_frame = tk.Frame(self, bg=P["panel"])
        self.text = tk.Text(self._text_frame, height=7, wrap="none", font=FONT_MONO_SMALL, bg=P["bg"],
                            fg="#c9cdd8", relief="flat", highlightthickness=0, state="disabled")
        ys = tk.Scrollbar(self._text_frame, command=self.text.yview)
        self.text.config(yscrollcommand=ys.set)
        ys.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)
        self._update_nav()

    # Make one small flat button (Back / Root).
    def _nav_button(self, parent, text, command):
        b = tk.Button(parent, text=text, command=command, font=FONT_SMALL, bg=P["button"], fg=P["text"],
                      activebackground=P["button_hover"], activeforeground=P["text"],
                      disabledforeground=P["faint"], relief="flat", bd=0, padx=8, pady=2,
                      highlightthickness=0, cursor="hand2")
        b.pack(side="left", padx=(0, 4))
        return b

    # ---- public ---------------------------------------------------------
    # Give the view the Game and the players' colors (called on every new game), then rebuild the legend.
    def set_context(self, game, human_key, comp_key, human_color, comp_color):
        self._game = game
        self._colors = {"human": human_color, "comp": comp_color, "comp_key": comp_key}
        for w in self.legend.winfo_children():
            w.destroy()
        for color, label in [(comp_color, "computer favored"), (human_color, "human favored"),
                             (P["slate"], "draw"), (P["accent"], "chosen line"),
                             (LOCAL, "best reply in zoomed branch")]:
            tk.Label(self.legend, text="\u25cf", fg=color, bg=P["panel"], font=FONT_SMALL).pack(side="left")
            tk.Label(self.legend, text=label + "   ", fg=P["muted"], bg=P["panel"], font=FONT_SMALL).pack(side="left")
        tk.Label(self.legend, text="\u25cb pruned", fg=P["muted"], bg=P["panel"], font=FONT_SMALL).pack(side="left")

    # Forget the current tree (used when a new game starts).
    def clear(self):
        self._root = None
        self._path, self._steps = [], []
        self.info.config(text="")
        self.set_text("")
        self._update_nav()
        self._redraw()

    # Show a new search tree, starting at its root.
    def show(self, root, root_state, chosen_col, k=None):
        """Display a new search tree, starting at its root."""
        self._root, self._state, self._k = root, root_state, k
        self._path, self._steps = [root], []
        # find the chosen line: start at the root and keep following the best child
        self._pv = {id(root)}
        n = root
        while n is not None and n.children:
            n = self._best(n)
            if n is not None:
                self._pv.add(id(n))
        self.info.config(text="Hover a node for details \u00b7 click a node to zoom in")
        self._update_nav()
        self._redraw()

    # Replace the text in the preview box (it is read-only, so unlock it first).
    def set_text(self, text):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", text)
        self.text.config(state="disabled")

    # ---- navigation -----------------------------------------------------
    # Zoom in: make the clicked node(s) the new top of the drawing.
    def _zoom(self, nodes):
        self._steps.append(len(self._path))
        self._path.extend(nodes)
        self._update_nav()
        self._redraw()

    # Undo the last zoom.
    def _go_back(self):
        if self._steps:
            del self._path[self._steps.pop():]
            self._update_nav()
            self._redraw()

    # Jump back to the root of the tree.
    def _go_root(self):
        if self._root is not None:
            self._path, self._steps = [self._root], []
            self._update_nav()
            self._redraw()

    # Enable / disable Back and Root, and update the breadcrumb text (root > col 3 > ...).
    def _update_nav(self):
        zoomed = len(self._path) > 1
        for b in (self._back, self._home):
            b.config(state="normal" if zoomed else "disabled")
        # no tree yet: show a hint instead
        if not self._path:
            self._crumb.config(text="")
            return
        crumb = " \u203a ".join(["root"] + [f"col {n.move}" for n in self._path[1:]])
        d = len(self._path) - 1
        if self._k:
            crumb += f"   \u00b7   plies {d}\u2013{min(d + 2, self._k)} of K={self._k}"
        self._crumb.config(text=crumb)

    # Needed to work out which columns were pruned.
    def _focus_state(self):
        """Board state at the node being viewed (replay the moves from the root)."""
        state = self._state
        for n in self._path[1:]:
            state = self._game.result(state, n.move)
        return state

    # ---- drawing helpers ------------------------------------------------
    # Show or hide the text preview.
    def _toggle_text(self):
        if self._text_frame.winfo_ismapped():
            self._text_frame.pack_forget()
            self._toggle.config(text="\u25b8 Console output preview")
        else:
            self._text_frame.pack(fill="x", pady=(2, 0))
            self._toggle.config(text="\u25be Console output preview")

    # Node color from its value: computer's color if positive, human's if negative, grey if 0.
    def _fill(self, v):
        if v is None or v == 0:
            return P["slate"], "#ffffff"
        other = "r" if self._colors["comp_key"] == "y" else "y"
        return ((self._colors["comp"], ON_COLOR[self._colors["comp_key"]]) if v > 0
                else (self._colors["human"], ON_COLOR[other]))

    # The child that gave this node its value (the move the search picked).
    @staticmethod
    def _best(node):
        """Child that decided this node's value (first child with an equal value)."""
        return next((g for g in node.children if g.value == node.value), None) if node else None

    # Outline color: teal = chosen line, purple = best reply in a zoomed branch, none otherwise.
    def _hl(self, node, local):
        """Highlight colour: teal on the chosen line, purple for the best reply in a
        zoomed-in branch that is not the chosen line, '' (none) otherwise."""
        if id(node) in self._pv:
            return P["accent"]
        return LOCAL if local else ""

    # Make a unique tag so a circle and its label share the same mouse actions.
    def _tag(self):
        self._tagn += 1
        return f"n{self._tagn}"

    # Add mouse actions to a drawn item: hover shows its details, click runs 'action' (if there is one).
    def _attach(self, tag, text, action=None, hint=""):
        c = self.canvas
        shown = text + (f" \u00b7 {hint}" if action and hint else "")
        c.tag_bind(tag, "<Enter>", lambda e: (self.info.config(text=shown), c.config(cursor="hand2" if action else "")))
        c.tag_bind(tag, "<Leave>", lambda e: c.config(cursor=""))
        if action:
            c.tag_bind(tag, "<Button-1>", lambda e: action())

    # Build the hover text: path, MAX/MIN, value, alpha/beta window, leaf / pruned.
    def _describe(self, n, path):
        s = f"{path} \u00b7 {n.kind} \u00b7 v={fmt(n.value)} \u00b7 entry window [a={fmt(n.alpha)}, b={fmt(n.beta)}]"
        if not n.children:
            s += " \u00b7 leaf"
        if n.pruned:
            s += f" \u00b7 pruned {n.pruned} sibling(s)"
        return s

    # Draw the tree for the node at the top. Order: lines first, then dots and circles on top of them.
    def _redraw(self):
        c = self.canvas
        c.delete("all")
        c.config(cursor="")
        # canvas width (at least 520)
        W = max(c.winfo_width(), 520)
        if not self._path:
            c.create_text(W / 2, self.HEIGHT / 2, text="Play a move to see the computer's minimax tree",
                          fill=P["muted"], font=FONT_SMALL)
            return
        # focus = the node at the top of the drawing
        focus = self._path[-1]
        # board at the focus node (used to find pruned columns)
        fstate = self._focus_state() if self._game is not None else None
        # margins; X(col) is the x position of a column
        left, right = 56, 14
        colw = (W - left - right) / self.cols
        X = lambda col: left + (col + 0.5) * colw
        # spacing between the small dots under each node
        dx = min(10, colw / 8)
        mid = (self.cols - 1) / 2
        fx = (left + W - right) / 2
        y0, y1, y2 = self.Y
        # the MAX / MIN labels on the left of each row
        kinds = [focus.kind, focus.children[0].kind if focus.children else "",
                 next((g.kind for n in focus.children for g in n.children), "")]
        for y, k in zip(self.Y, kinds):
            c.create_text(6, y + 4, text=k, anchor="w", fill=P["faint"], font=FONT_SMALL)
        # the top node is a leaf: nothing below it
        if not focus.children:
            c.create_text(fx, 100, text="leaf node \u2014 nothing below it (heuristic or terminal value)",
                          fill=P["muted"], font=FONT_SMALL)

        # best child of the top node (gets the highlight)
        pv1 = self._best(focus)
        # things to draw later, on top of the lines
        dots, pruned1 = [], []
        # ---- edges (and collect what to draw on top) ----
        # skipped columns are not in the tree: they are the last ones in game.actions()
        if focus.pruned and fstate is not None:
            for col in self._game.actions(fstate)[len(focus.children):]:
                c.create_line(fx, y0 + self.R, X(col), y1 - 10, fill="#2a2e3a", dash=(2, 3))
                pruned1.append(col)
        # for each level-1 node: line from the top node, and lines to its level-2 dots
        for n1 in focus.children:
            x1 = X(n1.move)
            hl1 = self._hl(n1, n1 is pv1)
            pv2 = self._best(n1) if n1 is pv1 else None
            c.create_line(fx, y0 + self.R, x1, y1 - self.R, fill=hl1 or "#343948", width=2.5 if hl1 else 1)
            for n2 in n1.children:
                x2 = x1 + (n2.move - mid) * dx
                hl2 = self._hl(n2, n2 is pv2)
                c.create_line(x1, y1 + self.R, x2, y2 - 5, fill=hl2 or "#2a2e3a", width=2 if hl2 else 1)
                zoom = [n1, n2] if n2.children else None
                dots.append((x2, n2, f"col {n1.move} \u2192 col {n2.move}", False, hl2, zoom))
            if n1.pruned and fstate is not None:
                s1 = self._game.result(fstate, n1.move)
                for col in self._game.actions(s1)[len(n1.children):]:
                    x2 = x1 + (col - mid) * dx
                    c.create_line(x1, y1 + self.R, x2, y2 - 5, fill="#2a2e3a", dash=(2, 3))
                    dots.append((x2, None, f"col {n1.move} \u2192 col {col} \u00b7 pruned (never expanded)", True, "", None))
        # ---- level 2 dots ----
        # level-2 dots: pruned ones are hollow, the others are filled by value
        for x2, n2, path, pruned, on, zoom in dots:
            tag = self._tag()
            if pruned:
                c.create_oval(x2 - 4, y2 - 4, x2 + 4, y2 + 4, outline=P["slate"], dash=(2, 2), tags=tag)
                self._attach(tag, path)
            else:
                c.create_oval(x2 - 4.5, y2 - 4.5, x2 + 4.5, y2 + 4.5, fill=self._fill(n2.value)[0],
                              outline=on, width=2, tags=tag)
                self._attach(tag, self._describe(n2, path), (lambda z=zoom: self._zoom(z)) if zoom else None,
                             "click to zoom in")
        # ---- level 1 nodes ----
        # pruned level-1 nodes: hollow dashed circles
        for col in pruned1:
            tag, x1 = self._tag(), X(col)
            c.create_oval(x1 - 10, y1 - 10, x1 + 10, y1 + 10, outline=P["slate"], dash=(2, 2), tags=tag)
            c.create_text(x1, y1 + 26, text=f"col {col}", fill=P["faint"], font=FONT_SMALL)
            self._attach(tag, f"col {col} \u00b7 pruned (never expanded)")
        # each level-1 circle with its value and column label
        for n1 in focus.children:
            x1 = X(n1.move)
            hl1 = self._hl(n1, n1 is pv1)
            f, t = self._fill(n1.value)
            tag = self._tag()
            c.create_oval(x1 - self.R, y1 - self.R, x1 + self.R, y1 + self.R, fill=f,
                          outline=hl1, width=3, tags=tag)
            c.create_text(x1, y1, text=fmt(n1.value), fill=t, font=("Segoe UI", 9, "bold"), tags=tag)
            lab = c.create_text(x1, y1 + 26, text=f"col {n1.move}", fill=P["muted"], font=FONT_SMALL)
            # put a background behind the label so the lines don't cross the text
            bb = c.bbox(lab)
            bg = c.create_rectangle(bb[0] - 2, bb[1], bb[2] + 2, bb[3], fill=P["panel"], outline="")
            c.tag_raise(lab, bg)
            self._attach(tag, self._describe(n1, f"col {n1.move}"),
                         (lambda n=n1: self._zoom([n])) if n1.children else None, "click to zoom in")
        # ---- focus node (click to go back one zoom when zoomed) ----
        f, t = self._fill(focus.value)
        tag = self._tag()
        c.create_oval(fx - self.R, y0 - self.R, fx + self.R, y0 + self.R, fill=f, outline=self._hl(focus, True), width=3, tags=tag)
        c.create_text(fx, y0, text=fmt(focus.value), fill=t, font=("Segoe UI", 9, "bold"), tags=tag)
        name = "root" if focus.move is None else f"col {focus.move}"
        self._attach(tag, self._describe(focus, name), self._go_back if self._steps else None, "click to go back")