import argparse
import platform
import sys
import time

from game.game import Game
from game_search.heuristic import heuristic, SCORE_WEIGHT
from game_search.minimax import AlphaBetaSearch
from game_search.stats import SearchStats

# Start positions: a list of columns played from an empty board (red moves first).
POSITIONS = {
    "empty board": [],
    "mid-game (8 discs)": [3, 3, 2, 4, 4, 2, 1, 5],
}


def build_state(game, moves):
    state = game.initial_state("r")
    for col in moves:
        state = game.result(state, col)
    return state


def plain_minimax(game, state, player, K):
    """Minimax with NO pruning. Same depth cut-off and evaluation as the real agent.

    Returns (root value, best move, nodes expanded). Ties keep the first (lowest)
    column, exactly like AlphaBetaSearch, so the chosen move is comparable."""
    nodes = 0

    def value(s, depth, maximizing):
        nonlocal nodes
        nodes += 1
        if game.is_terminal(s):
            return SCORE_WEIGHT * game.utility(s, player)
        if depth == K:
            return heuristic(game, s, player)
        vals = [value(game.result(s, a), depth + 1, not maximizing) for a in game.actions(s)]
        return max(vals) if maximizing else min(vals)

    best_v, best_move = float("-inf"), None
    nodes += 1                                   # count the root
    for a in game.actions(state):
        v = value(game.result(state, a), 1, False)
        if v > best_v:
            best_v, best_move = v, a
    return best_v, best_move, nodes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-k", type=int, default=7, help="largest K to test (default 7)")
    ap.add_argument("--max-plain", type=int, default=7,
                    help="largest K for plain minimax (default 7; it grows ~7^K)")
    args = ap.parse_args()

    game = Game()
    print(f"Python {platform.python_version()} on {platform.system()} {platform.machine()}\n")

    for label, moves in POSITIONS.items():
        state = build_state(game, moves)
        player = game.to_move(state)
        print(f"=== {label} (computer = '{player}' to move) ===")
        print(f"{'K':>2} | {'nodes (plain)':>14} {'nodes (a-b)':>12} {'saved':>7} | "
              f"{'time plain':>10} {'time a-b':>9} | {'move':>4} {'same?':>5}")
        print("-" * 78)

        for K in range(1, args.max_k + 1):
            # alpha-beta (the real agent)
            stats = SearchStats()
            t0 = time.perf_counter()
            ab_move, root = AlphaBetaSearch(game, K, stats).search(state)
            t_ab = time.perf_counter() - t0
            ab_nodes = stats.nodes_expanded

            if K <= args.max_plain:
                t0 = time.perf_counter()
                pv, pm, p_nodes = plain_minimax(game, state, player, K)
                t_plain = time.perf_counter() - t0
                same = (pv == root.value)
                saved = 100 * (1 - ab_nodes / p_nodes)
                print(f"{K:>2} | {p_nodes:>14,} {ab_nodes:>12,} {saved:>6.1f}% | "
                      f"{t_plain:>9.3f}s {t_ab:>8.3f}s | {ab_move:>4} {'yes' if same else 'NO!':>5}")
            else:
                print(f"{K:>2} | {'(skipped)':>14} {ab_nodes:>12,} {'':>7} | "
                      f"{'':>10} {t_ab:>8.3f}s | {ab_move:>4} {'':>5}")
            sys.stdout.flush()
        print()


if __name__ == "__main__":
    main()