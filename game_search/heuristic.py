from game.board_utils import EMPTY, windows, other

SCORE_WEIGHT = 160                      # one completed four
THREAT_MOVER = 45                       # playable three, owner is the side to move
THREAT_WAITING = 22                     # playable three, owner is NOT to move (opponent can block it)
FLOATING_GOOD_PARITY = 14               # floating three, missing cell on owner's favourable row
FLOATING_BAD_PARITY = 6                 # floating three, missing cell on the other parity
OPEN_TWO = 4                            # two discs plus two empty cells in a window
COLUMN_WEIGHT = [0, 1, 2, 4, 2, 1, 0]   # per disc, by column (for 7 columns)


def _column_weights(cols):
    # column weights for any width: use the table for 7 columns, else a triangle shape
    if cols == len(COLUMN_WEIGHT):
        return COLUMN_WEIGHT
    mid = (cols - 1) / 2
    return [round(4 * (1 - abs(c - mid) / (mid + 1))) for c in range(cols)]


def heuristic_breakdown(game, state, player):
    # return a dict of the components of the heuristic evaluation for the given player in the given state
    board = state.board
    rows, cols = len(board), len(board[0])
    opp = other(player)

    # calculate the score of completed fours
    fours_me = state.fours_r if player == "r" else state.fours_y
    fours_opp = state.fours_y if player == "r" else state.fours_r
    score = SCORE_WEIGHT * (fours_me - fours_opp)

    # full board: only the exact score matters (the true value of the game)
    if all(board[0][c] != EMPTY for c in range(cols)):
        return {"score": score, "total": score}

    first = game.first_player
    threats = floating = twos = 0
    for win in windows(rows, cols):
        mine = theirs = 0
        empty_cell = None
        for (r, c) in win: # count the discs in this window for each player
            v = board[r][c]
            if v == player:
                mine += 1
            elif v == opp:
                theirs += 1
            else:
                empty_cell = (r, c)
        if mine and theirs:  # dead window
            continue                                  
        n, sign, owner = (mine, 1, player) if mine else (theirs, -1, opp) # owner is the player who has discs in this window
        if n == 3:
            r, c = empty_cell
            playable = (r == rows - 1) or board[r + 1][c] != EMPTY # true if the cell below is filled or if it's the bottom row
            if playable:
                w = THREAT_MOVER if state.turn == owner else THREAT_WAITING
                threats += sign * w
            else:
                odd_row = (rows - r) % 2 == 1         # row counted from the bottom, 1-based
                good = odd_row == (owner == first)    # first player likes odd rows, second even
                floating += sign * (FLOATING_GOOD_PARITY if good else FLOATING_BAD_PARITY)
        elif n == 2:
            twos += sign * OPEN_TWO

    # calculate the positional score based on column weights
    cw = _column_weights(cols)
    position = 0
    for r in range(rows):
        for c in range(cols):
            if board[r][c] == player:
                position += cw[c]
            elif board[r][c] == opp:
                position -= cw[c]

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