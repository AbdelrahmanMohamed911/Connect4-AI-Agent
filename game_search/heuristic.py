SCORE_WEIGHT = 160                 # one completed four
THREAT_MOVER = 45                  # playable three, owner is the side to move
THREAT_WAITING = 22                # playable three, owner is NOT to move (can still be blocked)
FLOATING_GOOD_PARITY = 14          # floating three, missing cell on owner's favourable row
FLOATING_BAD_PARITY = 6            # floating three, missing cell on the other parity
OPEN_TWO = 4                       # two + two empty cells
COLUMN_WEIGHT = [0, 1, 2, 4, 2, 1, 0]   # per disc, by column (for 7 columns)

EMPTY = " "
_DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]
_WINDOW_CACHE = {}


def _windows(rows, cols):
    """All 4-cell windows of the board, built once per board size (69 for 6x7)."""
    key = (rows, cols)
    if key not in _WINDOW_CACHE:
        wins = []
        for r in range(rows):
            for c in range(cols):
                for dr, dc in _DIRS:
                    er, ec = r + 3 * dr, c + 3 * dc
                    if 0 <= er < rows and 0 <= ec < cols:
                        wins.append([(r + i * dr, c + i * dc) for i in range(4)])
        _WINDOW_CACHE[key] = wins
    return _WINDOW_CACHE[key]


def _other(p):
    return "y" if p == "r" else "r"


def _column_weights(cols):
    """Column weights for any width: use the table for 7 columns, else a triangle shape."""
    if cols == len(COLUMN_WEIGHT):
        return COLUMN_WEIGHT
    mid = (cols - 1) / 2
    return [round(4 * (1 - abs(c - mid) / (mid + 1))) for c in range(cols)]


def heuristic_breakdown(game, state, player):
    """Return {term_name: weighted value, ..., "total": h} from `player`'s point of view."""
    board = state.board
    rows, cols = len(board), len(board[0])
    opp = _other(player)

    fours_me = state.fours_r if player == "r" else state.fours_y
    fours_opp = state.fours_y if player == "r" else state.fours_r
    score = SCORE_WEIGHT * (fours_me - fours_opp)

    # Full board: only the exact score matters (the true value of the game).
    if all(board[0][c] != EMPTY for c in range(cols)):
        return {"score": score, "total": score}

    # Who moved first?  An even number of discs on the board means the first player is to move.
    discs = sum(1 for r in range(rows) for c in range(cols) if board[r][c] != EMPTY)
    first = state.turn if discs % 2 == 0 else _other(state.turn)

    threats = floating = twos = 0
    for win in _windows(rows, cols):
        mine = theirs = 0
        empty_cell = None
        for (r, c) in win:
            v = board[r][c]
            if v == player:
                mine += 1
            elif v == opp:
                theirs += 1
            else:
                empty_cell = (r, c)
        if mine and theirs:
            continue                                  # dead window
        n, sign, owner = (mine, 1, player) if mine else (theirs, -1, opp)
        if n == 3:
            r, c = empty_cell
            playable = (r == rows - 1) or board[r + 1][c] != EMPTY
            if playable:
                w = THREAT_MOVER if state.turn == owner else THREAT_WAITING
                threats += sign * w
            else:
                odd_row = (rows - r) % 2 == 1         # row counted from the bottom, 1-based
                good = odd_row == (owner == first)    # first player likes odd rows, second even
                floating += sign * (FLOATING_GOOD_PARITY if good else FLOATING_BAD_PARITY)
        elif n == 2:
            twos += sign * OPEN_TWO

    cw = _column_weights(cols)
    position = sum(cw[c] * ((board[r][c] == player) - (board[r][c] == opp))
                   for r in range(rows) for c in range(cols))

    parts = {
        "score": score,
        "playable threats": threats,
        "floating threes": floating,
        "open twos": twos,
        "position": position,
    }
    parts["total"] = sum(parts.values())
    return parts


def heuristic(game, state, player):
    return heuristic_breakdown(game, state, player)["total"]