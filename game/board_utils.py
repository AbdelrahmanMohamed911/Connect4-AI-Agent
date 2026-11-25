ROWS, COLS = 6, 7
EMPTY = " "
DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]
WINDOW_CACHE = {}

def other(p):
    return "y" if p == "r" else "r"

def windows(rows, cols):
    # all 4-cell windows of the board, built once per board size (69 for 6x7)
    key = (rows, cols)
    if key not in WINDOW_CACHE:
        wins = []
        for r in range(rows):
            for c in range(cols):
                for dr, dc in DIRS:
                    er, ec = r + 3 * dr, c + 3 * dc  # window end
                    if 0 <= er < rows and 0 <= ec < cols: # append in bound windows only
                        wins.append([(r + i * dr, c + i * dc) for i in range(4)])
        WINDOW_CACHE[key] = wins
    return WINDOW_CACHE[key]