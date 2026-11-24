DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]   # horizontal, vertical, two diagonals

def new_fours(board, r, c, color):
    rows, cols = len(board), len(board[0])
    count = 0
    for dr, dc in DIRS:
        for k in range(4):                          # the new disc is the k-th cell of the window
            sr, sc = r - k * dr, c - k * dc         # window start
            er, ec = sr + 3 * dr, sc + 3 * dc       # window end

            # if the window is out of bounds, skip it
            if not (0 <= sr < rows and 0 <= sc < cols and 0 <= er < rows and 0 <= ec < cols):
                continue

            # if all four cells in the window have the same color as the new disc, count it
            if all(board[sr + i * dr][sc + i * dc] == color for i in range(4)):
                count += 1
    return count


def count_fours(board, color):
    # Full-board scan of every window of 4 for testing
    rows, cols = len(board), len(board[0])
    total = 0
    for r in range(rows):
        for c in range(cols):
            for dr, dc in DIRS:
                er, ec = r + 3 * dr, c + 3 * dc
                if 0 <= er < rows and 0 <= ec < cols:
                    if all(board[r + i * dr][c + i * dc] == color for i in range(4)):
                        total += 1
    return total