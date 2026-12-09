"""Run from the repository root with: py -m tournament.tournament"""
from game.game import ConnectFour
from agents.random_agent import RandomAgent
from agents.mcts import MCTS
from agents.alpha_beta import AlphaBetaAgent
import csv
from pathlib import Path
import time

ALPHA_BETA_DEPTH = 4
MCTS_SIMULATIONS = 1000

class MCTSAgent:
    def __init__(self, simulations=1000):
        self.mcts = MCTS(simulations)


    def choose_move(self, game):
        return self.mcts.search(game)

def create_agent(name):
    if name == "Random":
        return RandomAgent()
    elif name == "MCTS":
        return MCTSAgent(simulations=MCTS_SIMULATIONS)
    elif name == "Alpha-Beta":
        return AlphaBetaAgent(depth=ALPHA_BETA_DEPTH)
    else:
        raise ValueError(f"Unknown agent name: {name}")

def play_game(player1, player2):
    game = ConnectFour()
    agents = {1: player1, 2: player2}
    move_count = 0

    decision_times = {1: 0.0, 2: 0.0}
    decisions = {1: 0, 2: 0}
    nodes_explored = {1: 0, 2: 0}

    while not game.is_terminal():
        player = game.current_player
        start_time = time.perf_counter()
        move = agents[player].choose_move(game.clone())
        elapsed = time.perf_counter() - start_time

        if move not in game.legal_moves():
            raise ValueError(f"Player {player} made an illegal move: {move}")

        game.apply_move(move)
        move_count += 1
        decision_times[player] += elapsed
        decisions[player] += 1
        nodes_explored[player] += getattr(agents[player], 'nodes_explored', 0)

    return game.get_winner(), move_count, decision_times, decisions, nodes_explored


if __name__ == "__main__":
    results = []
    matchups = [
        ("MCTS", "Random"),
        ("Alpha-Beta", "Random"),
        ("Alpha-Beta", "MCTS"),
    ]

    for matchup_number, (agent1_name, agent2_name) in enumerate(matchups):
        print(f"\n{agent1_name} vs {agent2_name}")

        for number in range(1, 101):
                if number % 2 == 1:
                    player1_name = agent1_name
                    player2_name = agent2_name
                else:
                    player1_name = agent2_name
                    player2_name = agent1_name
                
                player1 = create_agent(player1_name)
                player2 = create_agent(player2_name)
        
                winner, moves, decision_times, decisions, nodes_explored = play_game(player1, player2)
        
                if winner == 0:
                    winning_agent = "Draw"
                elif winner == 1:
                    winning_agent = player1_name
                else:
                    winning_agent = player2_name

                results.append({
                    "Matchup": f"{agent1_name} vs {agent2_name}",
                    "game": number,
                    "player1": player1_name,
                    "player2": player2_name,
                    "winner": winner,
                    "winning_agent": winning_agent,
                    "moves": moves,
                    "player1_decisions": decisions[1],
                    "player2_decisions": decisions[2],
                    "player1_decision_time": round(decision_times[1], 4),
                    "player2_decision_time": round(decision_times[2], 4),
                    "alpha_beta_nodes_explored": nodes_explored[1] + nodes_explored[2],
                    "alpha_beta_depth": ALPHA_BETA_DEPTH if "Alpha-Beta" in (player1_name, player2_name) else "",
                    "MCTS_simulations": MCTS_SIMULATIONS if "MCTS" in (player1_name, player2_name) else "",
                })
        
                print(f"Game {number}: Winner = {winner}, Moves = {moves}")


    summary_rows = []

    for agent1_name, agent2_name in matchups:
        matchup_name = f"{agent1_name} vs {agent2_name}"

        games = [row for row in results if row["Matchup"] == matchup_name]

        draws = sum(row["winning_agent"] == "Draw" for row in games)

        for agent in (agent1_name, agent2_name):
            wins = sum(row["winning_agent"] == agent for row in games)
            summary_rows.append({
                "row_type": "summary",
                "matchup": matchup_name,
                "agent": agent,
                "games_played": len(games),
                "wins": wins,
                "draws": draws,
                "win_rate": round(wins / len(games) * 100, 2) if games else 0.0,
            })

    for agent in ["Random", "MCTS", "Alpha-Beta"]:
        games = [row for row in results if agent in (row["player1"], row["player2"])]
        wins = sum(row["winning_agent"] == agent for row in games)
        draws = sum(row["winning_agent"] == "Draw" for row in games)

        summary_rows.append({
            "row_type": "overall_summary",
            "agent": agent,
            "games_played": len(games),
            "wins": wins,
            "draws": draws,
            "win_rate": round(wins / len(games) * 100, 2) if games else 0.0,
        })

    


    Path("results").mkdir(exist_ok=True)

    with open("results/tournament_results.csv","w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Summary of Tournament Results"])
        writer.writerow(["Type", "Matchup", "Agent", "Games Played", "Wins", "Draws", "Win Rate"])
        
        for row in summary_rows:
           
            writer.writerow(["Overall" if row["row_type"] == "overall_summary" else "Matchup",
                            row.get("matchup", "All matchups"),
                            row["agent"],
                            row["games_played"], 
                            row["wins"], 
                            row["draws"], 
                            row["win_rate"]
                            ])
        writer.writerow([])
        writer.writerow(["Single Game Results"])  

        fieldnames = list(results[0].keys())
        writer.writerow(fieldnames)
        for row in results:
            writer.writerow([row.get(field, "") for field in fieldnames])
        

    player1_wins = sum(r["winner"] == 1 for r in results)
    player2_wins = sum(r["winner"] == 2 for r in results)
    draws = sum(r["winner"] == 0 for r in results)

    print(f"Player 1 wins: {player1_wins}")
    print(f"Player 2 wins: {player2_wins}")
    print(f"Draws: {draws}")
