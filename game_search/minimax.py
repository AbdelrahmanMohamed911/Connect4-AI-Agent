import math
from game_search.tree_node import Node
from game_search.heuristic import heuristic, SCORE_WEIGHT

class AlphaBetaSearch:
    def __init__(self, game, K, stats):
        self.game = game         # game object that defines the rules and mechanics of the game
        self.K = K               # maximum search depth
        self.stats = stats       # search statistics (nodes expanded, nodes pruned, ...)

    def search(self, state):
        player = self.game.to_move(state)
        root = Node("MAX", None, -math.inf, math.inf)
        value, move = self.max_value(state, player, 0, -math.inf, math.inf, root)
        return move, root

    def max_value(self, state, player, depth, alpha, beta, node):
        self.stats.nodes_expanded += 1
    
        if self.game.is_terminal(state):
            # calculate the exact utility of the terminal state for the player
            self.stats.leaves_evaluated += 1
            node.value = SCORE_WEIGHT * self.game.utility(state, player)
            node.board = state.board
            return node.value, None

        if depth == self.K:
            # estimate the utility of the state using a heuristic function
            self.stats.leaves_evaluated += 1
            node.value = heuristic(self.game, state, player)
            node.board = state.board
            return node.value, None

        v, move = -math.inf, None
        actions = self.game.actions(state)
        for i, a in enumerate(actions):
            child = Node("MIN", a, alpha, beta)
            node.add_child(child)
            v2, a2 = self.min_value(self.game.result(state, a), player, depth + 1, alpha, beta, child)

            # update the best value and move if a greater value is found (maximize)
            if v2 > v:
                v, move = v2, a
                alpha = max(alpha, v)

            # prune the remaining branches if the current value is greater than or equal to beta (minimize player has a better option)
            if v >= beta:
                node.value = v
                node.pruned = len(actions) - i - 1
                self.stats.nodes_pruned += node.pruned
                return v, move
            
        node.value = v
        return v, move

    def min_value(self, state, player, depth, alpha, beta, node):
        self.stats.nodes_expanded += 1

        if self.game.is_terminal(state):
            # calculate the exact utility of the terminal state for the player
            self.stats.leaves_evaluated += 1
            node.value = SCORE_WEIGHT * self.game.utility(state, player)
            node.board = state.board
            return node.value, None

        if depth == self.K:
            # estimate the utility of the state using a heuristic function
            self.stats.leaves_evaluated += 1
            node.value = heuristic(self.game, state, player)
            node.board = state.board
            return node.value, None

        v, move = math.inf, None
        actions = self.game.actions(state)
        for i, a in enumerate(actions):
            child = Node("MAX", a, alpha, beta)
            node.add_child(child)
            v2, a2 = self.max_value(self.game.result(state, a), player, depth + 1, alpha, beta, child)

            # update the best value and move if a lower value is found (minimize)
            if v2 < v:
                v, move = v2, a
                beta = min(beta, v)

            # prune the remaining branches if the current value is less than or equal to alpha (maximize player has a better option)
            if v <= alpha:
                node.value = v
                node.pruned = len(actions) - i - 1
                self.stats.nodes_pruned += node.pruned
                return v, move
            
        node.value = v
        return v, move