from game_loop import GameInstance
from board import InvalidMoveException

class ConsoleUI:
    def __init__(self, game_instance: GameInstance):
        self.__game = game_instance

        self.__PLAYER_ORDER = None
        self.__COMPUTER_ORDER = None

        self.__PRINT_MESSAGES = {
            "CHOOSE_ORDER": "What player would you like to be? First with 'X' (type 1 on keyboard) or second with 'O' (type 2 on keyboard)?",
            "CHOOSE_COLUMN": "What column would you like to choose? Type the number of the column (between 1 and 7)",
            "PLAYER_ORDER_ERROR": "Invalid player order. Please try again.",
            "INT_ERROR": "Invalid integer input. Please try again.",
            "PLAYER_TURN": "Your turn to play",
            "COMPUTER_TURN": "Computer's turn to play",
            "PLAYER_WINS": "You win!",
            "COMPUTER_WINS": "Computer wins!",
            "TIE": "No one wins!"
        }

    def __player_place_piece(self):
        print(self.__PRINT_MESSAGES["PLAYER_TURN"])
        print(self.__PRINT_MESSAGES["CHOOSE_COLUMN"])

        try:
            input_column = int(input("> "))
            self.__game.player_move(input_column)
        except ValueError:
            print(self.__PRINT_MESSAGES["INT_ERROR"])
            self.__player_place_piece()
        except InvalidMoveException as e:
            print(e)
            self.__player_place_piece()

    def __computer_place_piece(self):
        print(self.__PRINT_MESSAGES["COMPUTER_TURN"])
        self.__game.computer_move()

    def __main_loop(self):
        turn = 1
        while True:
            if turn == self.__PLAYER_ORDER:
                self.__player_place_piece()
            elif turn == self.__COMPUTER_ORDER:
                self.__computer_place_piece()

            turn = (turn % 2) + 1
            print(self.__game)

            is_there_winner = self.__game.check_win_condition()
            if is_there_winner == self.__PLAYER_ORDER:
                print(self.__PRINT_MESSAGES["PLAYER_WINS"])
                return
            if is_there_winner == self.__COMPUTER_ORDER:
                print(self.__PRINT_MESSAGES["COMPUTER_WINS"])
                return
            if self.__game.check_full_board():
                print(self.__PRINT_MESSAGES["TIE"])
                return

    def start(self):
        print(self.__PRINT_MESSAGES["CHOOSE_ORDER"])
        number_choice = input("> ")

        match number_choice:
            case "1":
                self.__PLAYER_ORDER = 1
                self.__COMPUTER_ORDER = 2
                self.__game.set_human_player_order(self.__PLAYER_ORDER)
                self.__game.set_computer_player_order(self.__COMPUTER_ORDER)
                self.__game.initialize_computer_player()
                self.__main_loop()

            case "2":
                self.__PLAYER_ORDER = 2
                self.__COMPUTER_ORDER = 1
                self.__game.set_human_player_order(self.__PLAYER_ORDER)
                self.__game.set_computer_player_order(self.__COMPUTER_ORDER)
                self.__game.initialize_computer_player()
                self.__main_loop()

            case _:
                print(self.__PRINT_MESSAGES["PLAYER_ORDER_ERROR"])
                self.start()