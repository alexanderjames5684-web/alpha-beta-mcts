"""Run from the repository root with: py -m tournament.tournament"""
from game.game import ConnectFour
from agents.random_agent import RandomAgent
from agents.mcts import MCTS
import csv
from pathlib import Path
import time

class MCTSAgent:
    def __init__(self, simulations=1000):
        self.mcts = MCTS(simulations)

    def choose_move(self, game):
        return self.mcts.search(game)

def play_game(player1, player2):
    game = ConnectFour()
    agents = {1: player1, 2: player2}
    move_count = 0

    while not game.is_terminal():
        player = game.current_player
        start_time = time.perf_counter()
        move = agents[player].choose_move(game.clone())
        elapsed = time.perf_counter() - start_time

        if move not in game.legal_moves():
            raise ValueError(f"Player {player} made an illegal move: {move}")

        game.apply_move(move)
        move_count += 1

    return game.get_winner(), move_count


if __name__ == "__main__":
    results = []

    for number in range(1, 101):
        mcts_agent = MCTSAgent(simulations=100)
        random_agent = RandomAgent()

        if number % 2 == 1:
            player1 = mcts_agent
            player2 = random_agent
            mcts_player = 1
        else:
            player1 = random_agent
            player2 = mcts_agent
            mcts_player = 2

        winner, moves = play_game(player1, player2)

        if winner == 0:
            winning_agent = "Draw"
        elif winner == mcts_player:
            winning_agent = "MCTS"
        else:
            winning_agent = "Random"

        results.append({
            "game": number,
            "player1": "MCTS" if mcts_player == 1 else "Random",
            "player2": "Random" if mcts_player == 1 else "MCTS",
            "winner": winner,
            "winning_agent": winning_agent,
            "moves": moves
        })

        print(f"Game {number}: Winner = {winner}, Moves = {moves}")

    Path("results").mkdir(exist_ok=True)

    with open("results/tournament_results.csv","w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["game", "player1", "player2", "winner", "winning_agent", "moves"])
        writer.writeheader()
        writer.writerows(results)

    player1_wins = sum(r["winner"] == 1 for r in results)
    player2_wins = sum(r["winner"] == 2 for r in results)
    draws = sum(r["winner"] == 0 for r in results)

    print(f"Player 1 wins: {player1_wins}")
    print(f"Player 2 wins: {player2_wins}")
    print(f"Draws: {draws}")
