import math
import time


class AlphaBetaAgent:
    """Connect Four agent using Minimax search with alpha-beta pruning.

    depth controls how many moves ahead the agent looks. Higher depths
    play stronger but take longer to decide.
    """

    # A win is worth far more than any heuristic score, so the agent
    # always prefers a real win over a "good-looking" board.
    WIN_SCORE = 1_000_000

    def __init__(self, depth=4):
        self.depth = depth

        # Statistics from the most recent move, for the tournament.
        self.nodes_explored = 0
        self.last_decision_time = 0.0

    def search(self, game):
        """Same method name as the MCTS agent, so both agents are
        interchangeable in main.py and the tournament."""
        return self.choose_move(game)

    def choose_move(self, game):
        """Return the best column (0-6) for the player whose turn it is."""
        moves = game.legal_moves()

        if not moves:
            return None

        start_time = time.perf_counter()
        self.nodes_explored = 0

        # The agent plays for whoever is about to move.
        player = game.current_player

        best_move = None
        best_score = -math.inf
        alpha = -math.inf
        beta = math.inf

        # Try the center columns first. Good moves found early let
        # alpha-beta prune more branches later.
        for move in self._order_moves(moves, game):
            child = game.clone()
            child.apply_move(move)

            # After our move it is the opponent's turn, so the next
            # level of the tree is a minimizing level.
            score = self._minimax(child, self.depth - 1, alpha, beta,
                                  False, player)

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, best_score)

        self.last_decision_time = time.perf_counter() - start_time
        return best_move

    def _minimax(self, game, depth, alpha, beta, maximizing, player):
        """Score this position from the perspective of player.

        maximizing is True when it is player's turn and False when it
        is the opponent's turn.
        """
        self.nodes_explored += 1

        winner = game.get_winner()

        # A finished game gets an exact score. Adding the remaining
        # depth makes the agent prefer faster wins and slower losses.
        if winner is not None:
            if winner == player:
                return self.WIN_SCORE + depth
            if winner == 0:
                return 0
            return -self.WIN_SCORE - depth

        # Out of search depth, so estimate the position instead.
        if depth == 0:
            return self.evaluate(game, player)

        moves = self._order_moves(game.legal_moves(), game)

        if maximizing:
            value = -math.inf
            for move in moves:
                child = game.clone()
                child.apply_move(move)
                value = max(value, self._minimax(child, depth - 1, alpha,
                                                 beta, False, player))
                alpha = max(alpha, value)

                # The opponent already has a better option elsewhere,
                # so they will never let the game reach this branch.
                if alpha >= beta:
                    break
            return value

        value = math.inf
        for move in moves:
            child = game.clone()
            child.apply_move(move)
            value = min(value, self._minimax(child, depth - 1, alpha,
                                             beta, True, player))
            beta = min(beta, value)

            # We already have a better option elsewhere, so this
            # branch can be skipped.
            if alpha >= beta:
                break
        return value

    def _order_moves(self, moves, game):
        """Sort moves so columns closest to the center come first."""
        center_column = game.COLUMNS // 2
        return sorted(moves, key=lambda column: abs(column - center_column))

    def evaluate(self, game, player):
        """
        Give the current board a numerical score from the perspective
        of the specified player.

        Positive scores favor the player.
        Negative scores favor the opponent.

        The score combines control of the center column with every
        possible group of four spaces on the board.
        """

        # In this game, players are represented by 1 and 2.
        # Subtracting the current player from 3 gives us the other player.
        opponent = 3 - player

        # Connect Four has 7 columns, so integer division gives us
        # column index 3, which is the center column.
        center_column = game.COLUMNS // 2

        # Start with a neutral board score.
        score = 0

        # Examine every space in the center column.
        for row in range(game.ROWS):

            # Reward the player for occupying the center.
            if game.board[row][center_column] == player:
                score += 3

            # Penalize the player when the opponent controls the center.
            elif game.board[row][center_column] == opponent:
                score -= 3

        # Examine every horizontal group of four spaces on the board.
        for row in range(game.ROWS):
            for column in range(game.COLUMNS - 3):

                # Take four consecutive spaces from this row.
                window = game.board[row][column:column + 4]

                # Add this window's value to the overall board score.
                score += self._score_window(window, player)

        # Examine every vertical group of four spaces on the board.
        for column in range(game.COLUMNS):
            for row in range(game.ROWS - 3):

                # Build a four-space vertical window from top to bottom.
                window = [
                    game.board[row + offset][column]
                    for offset in range(4)
                ]

                # Add this window's value to the overall board score.
                score += self._score_window(window, player)

        # Examine every downward-right diagonal group of four spaces.
        for row in range(game.ROWS - 3):
            for column in range(game.COLUMNS - 3):

                # Build a four-space diagonal window.
                window = [
                    game.board[row + offset][column + offset]
                    for offset in range(4)
                ]

                # Add this window's value to the overall board score.
                score += self._score_window(window, player)

        # Examine every upward-right diagonal group of four spaces.
        for row in range(3, game.ROWS):
            for column in range(game.COLUMNS - 3):

                # Build a four-space diagonal window.
                window = [
                    game.board[row - offset][column + offset]
                    for offset in range(4)
                ]

                # Add this window's value to the overall board score.
                score += self._score_window(window, player)

        return score

    def _score_window(self, window, player):
        """
        Evaluate a group of four board spaces.

        A "window" is any four consecutive spaces that could potentially
        form a Connect Four: horizontal, vertical, or diagonal.

        Useful patterns for the player are rewarded and dangerous
        patterns created by the opponent are penalized.
        """

        # Players are represented by 1 and 2, so this gives us
        # the player on the opposite side.
        opponent = 3 - player

        # Count how many spaces in this group of four belong to
        # the player, the opponent, or are still empty.
        player_count = window.count(player)
        opponent_count = window.count(opponent)
        empty_count = window.count(0)

        # Start this four-space window with a neutral score.
        score = 0

        # A completed Connect Four is extremely valuable, so give it
        # a much larger score than any partial pattern.
        if player_count == 4:
            score += 100

        # Three pieces and one empty space means the player is one move
        # away from completing Connect Four, so reward this pattern.
        elif player_count == 3 and empty_count == 1:
            score += 5

        # Two pieces and two empty spaces is a smaller opportunity
        # that could grow into a threat later.
        elif player_count == 2 and empty_count == 2:
            score += 2

        # If the opponent has three pieces and one empty space, they are
        # one move away from winning. Penalize this pattern so the agent
        # will prefer moves that block the threat.
        if opponent_count == 3 and empty_count == 1:
            score -= 6

        # Penalize the opponent's developing pairs as well.
        elif opponent_count == 2 and empty_count == 2:
            score -= 2

        return score
