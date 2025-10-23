from board import GameGrid
from game_loop import GameInstance
from UI import ConsoleUI

if __name__ == '__main__':
    main_board = GameGrid()
    main_game_instance = GameInstance(main_board)
    main_ui = ConsoleUI(main_game_instance)
    main_ui.start()