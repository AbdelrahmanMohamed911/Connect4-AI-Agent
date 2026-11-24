from game.state import State
from game.scoring import new_fours

ROWS, COLS = 6, 7
EMPTY = " "

class Game:
    def initial_state(self, first_player="r"):
        board = tuple(tuple(EMPTY for _ in range(COLS)) for _ in range(ROWS))
        return State(board, first_player, 0, 0)

    def to_move(self, state):
        # return the current player to move, "r" or "y"
        return state.turn

    def actions(self, state):
        # search for all columns that are not full
        columns = []
        for col in range(COLS):
            if state.board[0][col] == EMPTY:
                columns.append(col)

        return columns

    def result(self, state, col):
        if not (0 <= col < COLS) or state.board[0][col] != EMPTY:
            raise ValueError("Invalid action: column is full or out of bounds.")

        # find the lowest empty row in the specified column
        for row in reversed(range(ROWS)):
            if state.board[row][col] == EMPTY:
                break

        # create a new board with the move applied
        new_board = []
        for r in range(ROWS):
            new_row = list(state.board[r])
            new_board.append(new_row)
            
        new_board[row][col] = state.turn
        new_board = tuple(tuple(r) for r in new_board)

        # update the turn
        if state.turn == "r": next_turn = "y"
        else: next_turn = "r"

        # update the fours count for the player who just played
        gained = new_fours(new_board, row, col, state.turn)
        fours_r, fours_y = state.fours_r, state.fours_y
        if state.turn == "r": fours_r += gained
        else: fours_y += gained

        return State(new_board, next_turn, fours_r, fours_y)

    def is_terminal(self, state):
        for c in range(COLS):
            if state.board[0][c] == EMPTY:
                    return False

        return True

    def utility(self, state, player):
        # calculate the utility of the state from the perspective of the given player
        if player == "r":
            return state.fours_r - state.fours_y
        
        return state.fours_y - state.fours_r