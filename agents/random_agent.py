import random 

class RandomAgent:
    def choose_move(self, game):
        moves = game.legal_moves()

        if not moves:
            raise ValueError("No legal moves available")

        return random.choice(moves)