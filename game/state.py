class State:
    def __init__(self, board, turn, fours_r, fours_y):
        self.board = board           # a tuple of tuples representing the game board
        self.turn = turn             # the player whose turn it is to move, "r" or "y"
        self.fours_r = fours_r       # the number of connected fours for player "r"
        self.fours_y = fours_y       # the number of connected fours for player "y"