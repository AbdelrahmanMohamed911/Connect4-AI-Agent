class SearchStats:
    def __init__(self):
        self.nodes_expanded = 0
        self.nodes_pruned = 0
        self.leaves_evaluated = 0
        self.elapsed_seconds = 0.0