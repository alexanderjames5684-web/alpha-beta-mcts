"""Run from the repository root with: python -m unittest -v test_alpha_beta"""

import random
import unittest

from agents.alpha_beta import AlphaBetaAgent
from game.game import ConnectFour


def play(moves):
    """Return a new game after playing the given columns in order."""
    game = ConnectFour()
    for move in moves:
        game.apply_move(move)
    return game


class AlphaBetaTests(unittest.TestCase):
    def test_returns_legal_move_on_empty_board(self):
        game = ConnectFour()
        move = AlphaBetaAgent(depth=4).choose_move(game)
        self.assertIn(move, game.legal_moves())

    def test_does_not_change_the_real_game(self):
        game = play([3, 3, 2])
        before = game.clone()
        AlphaBetaAgent(depth=4).choose_move(game)
        self.assertEqual(game.board, before.board)
        self.assertEqual(game.current_player, before.current_player)

    def test_takes_immediate_win(self):
        # X has three in a row on the bottom (columns 0-2). Column 3 wins.
        game = play([0, 0, 1, 1, 2, 2])
        self.assertEqual(AlphaBetaAgent(depth=4).choose_move(game), 3)

    def test_blocks_immediate_loss(self):
        # O threatens to win vertically in column 6, so X must block there.
        game = play([0, 6, 1, 6, 0, 6])
        self.assertEqual(AlphaBetaAgent(depth=4).choose_move(game), 6)

    def test_plays_for_player_two(self):
        # Same vertical threat, but now O is the one who can win.
        game = play([3, 6, 3, 6, 4, 6, 0])
        self.assertEqual(game.current_player, 2)
        self.assertEqual(AlphaBetaAgent(depth=4).choose_move(game), 6)

    def test_finished_game_returns_none(self):
        game = play([0, 1, 0, 1, 0, 1, 0])
        self.assertTrue(game.is_terminal())
        self.assertIsNone(AlphaBetaAgent(depth=4).choose_move(game))

    def test_search_matches_choose_move(self):
        game = play([3, 2])
        agent = AlphaBetaAgent(depth=3)
        self.assertEqual(agent.search(game), agent.choose_move(game))

    def test_records_statistics(self):
        agent = AlphaBetaAgent(depth=3)
        agent.choose_move(ConnectFour())
        self.assertGreater(agent.nodes_explored, 0)
        self.assertGreaterEqual(agent.last_decision_time, 0)

    def test_beats_random_player(self):
        random.seed(0)
        for agent_player in (1, 2):
            game = ConnectFour()
            agent = AlphaBetaAgent(depth=3)
            while not game.is_terminal():
                if game.current_player == agent_player:
                    game.apply_move(agent.choose_move(game))
                else:
                    game.apply_move(random.choice(game.legal_moves()))
            self.assertEqual(game.get_winner(), agent_player)


if __name__ == "__main__":
    unittest.main()
