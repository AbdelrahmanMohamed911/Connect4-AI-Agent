"""Find the cells that belong to connect-fours (used only to highlight them)."""


def find_fours(board, empty=" "):
    """Return the set of (row, col) cells that are part of any four in a row."""
    rows, cols = len(board), len(board[0])
    cells = set()
    for r in range(rows):
        for c in range(cols):
            p = board[r][c]
            if p == empty:
                continue
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                er, ec = r + 3 * dr, c + 3 * dc
                if 0 <= er < rows and 0 <= ec < cols and \
                        all(board[r + i * dr][c + i * dc] == p for i in range(4)):
                    cells.update((r + i * dr, c + i * dc) for i in range(4))
    return cells
