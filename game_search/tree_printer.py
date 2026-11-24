import math

def fmt(v):
    # format a node value / bound: ints without decimals, +-inf as text
    if v is None:
        return "?"
    if v == math.inf:
        return "+inf"
    if v == -math.inf:
        return "-inf"
    if float(v).is_integer():
        return str(int(v))
    return f"{v:.2f}"


def node_line(node, chosen=False):
    # one line describing a node: move, MAX/MIN, value, entry window, pruning
    label = "root" if node.move is None else f"col {node.move}"
    s = f"{label}  {node.kind}  v={fmt(node.value)}  [a={fmt(node.alpha)}, b={fmt(node.beta)}]"
    if not node.children:
        s += "  (leaf)"
    if node.pruned:
        s += f"  PRUNED {node.pruned} sibling(s)"
    if chosen:
        s += "  <== chosen"
    return s


def format_tree(root, max_depth=None, chosen_col=None, boards=False):
    # format the search tree rooted at `root` as a string for printing
    lines = []

    def walk(node, prefix, is_last, depth):
        # recursively walk the tree and add lines to `lines`
        if depth == 0:
            lines.append(node_line(node))
            child_prefix = ""
        else:
            connector = "`-- " if is_last else "|-- "
            chosen = depth == 1 and node.move == chosen_col
            lines.append(prefix + connector + node_line(node, chosen))
            child_prefix = prefix + ("    " if is_last else "|   ")
        if boards and node.board is not None and not node.children:
            for row in node.board:
                lines.append(child_prefix + "    " + " ".join(ch if ch != " " else "." for ch in row))
        if max_depth is not None and depth >= max_depth:
            if node.children:
                lines.append(child_prefix + f"... {len(node.children)} child node(s) not shown")
            return
        for i, child in enumerate(node.children):
            walk(child, child_prefix, i == len(node.children) - 1, depth + 1)

    walk(root, "", True, 0)
    return "\n".join(lines)
