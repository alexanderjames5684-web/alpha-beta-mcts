from game.game import ConnectFour
from agents.random_agent import RandomAgent

def play_game(player1, player2):
    game = ConnectFour()
    agents = {1: player1, 2: player2}
    move_count = 0

    while not game.is_terminal():
        player = game.current_player

        move = agents[player].choose_move(game.clone())

        if move not in game.legal_moves():
            raise ValueError(f"Player {player} made an illegal move: {move}")

        game.apply_move(move)
        move_count += 1

    return game.get_winner(), move_count


if __name__ == "__main__":
    for number in range(1,11):
        winner, move_count = play_game(RandomAgent(), RandomAgent())
        result  = ("Draw" if winner == 0 else f"Player {winner} wins")
        print(f"Game {number}: {result} in {move_count} moves") 