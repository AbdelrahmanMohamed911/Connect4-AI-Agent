class Node:
    def __init__(self, type, move, alpha, beta):
        self.kind = type          # "MAX" or "MIN"
        self.move = move          # column that led here (None for root)
        self.alpha = alpha        # best value for MAX along the path to this node
        self.beta = beta          # best value for MIN along the path to this node
        self.value = None         # best value for this node (None until computed) 
        self.board = None         # stored only for leaves
        self.children = []        # list of child nodes (empty for leaves)
        self.pruned = 0           # number of siblings skipped by pruning

    def add_child(self, child):
        self.children.append(child)