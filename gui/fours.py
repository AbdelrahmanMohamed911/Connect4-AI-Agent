from game.board_utils import windows

def find_fours(board, empty=" "):
    # return a set of all the cells that are part of a completed four in the given board
    cells = set()
    for w in windows(len(board), len(board[0])):
        p = board[w[0][0]][w[0][1]]  # the player in the first cell of the window
        if p != empty and all(board[r][c] == p for r, c in w):
            cells.update(w)
    return cells