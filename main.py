from agents.mcts import MCTS
from game.game import ConnectFour


def main():
    game = ConnectFour()
    ai = MCTS(iterations=1000)
    print("=" * 33)
    print("CONNECT FOUR".center(33))
    print("ALPHA-BETA vs MCTS".center(33))
    print("=" * 33)
    print("\nX = Player 1   O = Player 2")
    print("Connect four pieces to win!")
    print("Choose a column from 1 to 7. Enter q to quit.")
    game.display()

    while not game.is_terminal():
        if game.current_player == 1:
            try:
                choice = input(f"Player {game.current_player}, choose a column (1-7): ")
            except (EOFError, KeyboardInterrupt):
                print("\nGame closed.")
                return
            if choice.strip().lower() == "q":
                print("Game closed.")
                return

            try:
                column = int(choice)
            except ValueError:
                print("Enter a whole number from 1 to 7, or q to quit.")
                continue
            if not 1 <= column <= game.COLUMNS:
                print("Choose a column from 1 to 7.")
                continue
            try:
                game.apply_move(column - 1)
            except ValueError as error:
                print(error)
                continue
        else:
            game.apply_move(ai.search(game))
        game.display()

    if game.is_draw():
        print("Draw! The board is full.")
    else:
        print(f"Player {game.get_winner()} wins!")


if __name__ == "__main__":
    main()