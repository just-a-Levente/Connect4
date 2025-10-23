from board import GameGrid
from computer_player import ComputerPlayer

class GameInstance:
    def __init__(self, board: GameGrid):
        self.__board = GameGrid()
        self.__computer_player_inst: ComputerPlayer = None
        self.__human_player_order = None
        self.__computer_player_order = None

    @property
    def board(self):
        """
        :return: The board of the game at the time of the call
        """
        return self.__board

    def set_human_player_order(self, order: int):
        """
        Gives access to modify the number of the human player in the GameInstance
        :param order: The chosen number of the human player
        :return: None
        """
        self.__human_player_order = order

    def set_computer_player_order(self, order: int):
        """
        Gives access to modify the number of the computer player in the GameInstance
        :param order: The chosen number of the computer player
        :return: None
        """
        self.__computer_player_order = order

    def initialize_computer_player(self):
        """
        After the order of the players are set, this function is called to initialize the computer player with the appropriate order
        :return: None
        """
        self.__computer_player_inst = ComputerPlayer(self.__computer_player_order)

    def player_move(self, col: int):
        """
        Places a piece of the human player on the board
        :param col: The column in which the piece will fall down
        :return: None
        """
        self.__board.place_piece(col, self.__human_player_order)

    def computer_move(self):
        """
        Calls the AI's minimax algorithm, which gives back the best possible move, and places a piece of the computer player on the board
        :return: None
        """
        best_column_move = self.__computer_player_inst.calculate_computer_move(self.__board)
        self.__board.place_piece(best_column_move, self.__computer_player_order)

    def check_win_condition(self) -> int:
        """
        :return: Returns the number of the winning player or 0 if no one is winning
        """
        return self.__board.test_win_conditions()

    def check_full_board(self) -> bool:
        """
        :return: True, if the board is full, False otherwise
        """
        return self.__board.check_bitboard_full()

    def __str__(self):
        return self.__board.__str__()