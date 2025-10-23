from board import GameGrid

class ComputerPlayer:
    def __init__(self, computer_turn: int):
        """
        The ComputerPlayer object contains all the algorithms with which the AI can calculate its next best move (minimax)
        :param computer_turn: 1 if the AI is player 1, 2 if it's player 2
        """
        self.__computer_turn = computer_turn
        self.__best_next_move = 3
        # Constants and transposition table for minimax
        self.__DEPTH = 8
        self.__INFINITY = 1000000000
        self.__ORDER_OF_COLS = [3, 4, 2, 5, 1, 6, 0]
        self.__TRANSPOSITION_TABLE = {}

    def __score_position(self, board: GameGrid) -> int:
        """
        Returns a score of the board at a given turn, if no one has won yet
        :param board: The state of the board
        :return: The score (calculated from the difference between the AI's and the human player number of connections
        """
        p1_number_of_twos, p1_number_of_threes = board.count_sequences_of_player_pieces(1)
        p2_number_of_twos, p2_number_of_threes = board.count_sequences_of_player_pieces(2)

        if self.__computer_turn == 1:
            return p1_number_of_twos + p2_number_of_threes - (p2_number_of_twos + p1_number_of_threes)
        if self.__computer_turn == 2:
            return p2_number_of_twos + p2_number_of_threes - (p1_number_of_twos + p1_number_of_threes)

    def __evaluate_position(self, board: GameGrid) -> int:
        """
        Groups together the different ways to score a given board state (if someone wins or not)
        :param board: The state of the board
        :return: A final score of the given board
        """
        does_someone_win = board.test_win_conditions()
        match does_someone_win:
            case 0:
                if board.check_bitboard_full():
                    return 0
                return self.__score_position(board)
            case 1:
                if self.__computer_turn == 1:
                    return 22 - board.count_pieces_of_player(1)
                else:
                    return -(22 - board.count_pieces_of_player(1))
            case 2:
                if self.__computer_turn == 2:
                    return 22 - board.count_pieces_of_player(2)
                else:
                    return -(22 - board.count_pieces_of_player(2))

    def __minimax(self, board: GameGrid, depth: int, alpha: int, beta: int, which_player: int) -> int:
        """
        The AI's minimax algorithm (maximizes gains, minimizes losses from the human player), uses alpha-beta pruning, transposition tables and bitboards for faster computing time
        :param board: The state of the board
        :param depth: The amount of levels it can go down in the algorithm recursively (before calculating a score)
        :param alpha: The best score that the maximizing player (in this case, the AI) can be sure of at that level or above
        :param beta: The best score that the minimizing player (in this case, the human) can be sure of at that level or below
        :param which_player: An integer that specifies which player is next to move in the minimax (if it's the AI's turn, it's maximizing, otherwise it's minimizing)
        :return: The best score the AI can gain (also it changes the __next_best_move field, which will be used later)
        """
        if board.check_game_over() or depth == 0:
            return self.__evaluate_position(board)

        if which_player == self.__computer_turn:
            maximum_score = -self.__INFINITY
            for col in self.__ORDER_OF_COLS:
                if not board.check_col_full(col):
                    board.place_piece(col + 1, which_player)

                    score = 0
                    board_bitboard = board.get_bitboard()
                    if board_bitboard in self.__TRANSPOSITION_TABLE:
                        score = self.__TRANSPOSITION_TABLE[board_bitboard]
                    else:
                        next_player = 2 if which_player == 1 else 1
                        score = self.__minimax(board, depth - 1, alpha, beta, next_player)

                    if score > maximum_score:
                        maximum_score = score
                        if depth == self.__DEPTH:
                            self.__best_next_move = col+1

                    board.remove_piece(col)

                    alpha = max(alpha, maximum_score)
                    if beta <= alpha:
                        break

            return maximum_score

        else:
            minimum_score = self.__INFINITY
            for col in self.__ORDER_OF_COLS:
                if not board.check_col_full(col):
                    board.place_piece(col + 1, which_player)

                    score = 0
                    board_bitboard = board.get_bitboard()
                    if board_bitboard in self.__TRANSPOSITION_TABLE:
                        score = self.__TRANSPOSITION_TABLE[board_bitboard]
                    else:
                        next_player = 2 if which_player == 1 else 1
                        score = self.__minimax(board, depth - 1, alpha, beta, next_player)

                    if score < minimum_score:
                        minimum_score = score
                        if depth == self.__DEPTH:
                            self.__best_next_move = col+1

                    board.remove_piece(col)

                    beta = min(beta, minimum_score)
                    if beta <= alpha:
                        break

            return minimum_score

    def calculate_computer_move(self, board: GameGrid):
        """
        A wrapper function that actually calls the initial minimax algorithm, and after the minimax modifies the __next_best_move field, it will return the best move it can take at that board state (one of seven columns)
        :param board: The state of the board at that turn
        :return: The column which offers the AI the best next possible move
        """
        self.__minimax(board, self.__DEPTH, -self.__INFINITY, self.__INFINITY, self.__computer_turn)
        return self.__best_next_move