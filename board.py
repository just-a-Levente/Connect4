from texttable import Texttable

class InvalidMoveException(Exception):
    pass

class GameGrid:

    def __init__(self):
        """
        This object represents the 6x7 board of Connect4
        """
        # Constant size for the board
        self.__NUMBER_OF_ROWS = 6
        self.__NUMBER_OF_COLUMNS = 7
        self.__data = [[0 for _ in range(self.__NUMBER_OF_COLUMNS)] for _ in range(self.__NUMBER_OF_ROWS)]

        self.__last_empty_position_on_column = [5] * 7
        # Bitboard is used for passing the board state information in a much lighter form
        self.__aggregate_bitboard = (1 | (1<<7) | (1<<14) | (1<<21) | (1<<28) | (1<<35) | (1<<42))
        self.__player_1_bitboard = 0
        self.__player_2_bitboard = 0


    def place_piece(self, column: int, player_piece: int):
        """
        Drops a piece of the player specified to the last empty place of the chosen column, and updates the bitboard of the object
        :param column: The column into which the piece should be dropped
        :param player_piece: 1 or 2, designating the player's piece (1 for player 1, 2 for player 2)
        :raises InvalidMoveException: If the column provided is invalid or full, or if the player piece provided is invalid (not 1 and 2)
        :return: None
        """
        if column < 1 or column > self.__NUMBER_OF_COLUMNS:
            raise InvalidMoveException("Column choice must be between 1 and 7")
        if player_piece != 1 and player_piece != 2:
            raise InvalidMoveException("Player piece must be 1 or 2")

        row_position = self.__last_empty_position_on_column[column-1]
        if row_position == -1:
            raise InvalidMoveException("Chosen column is already full")

        self.__data[row_position][column-1] = player_piece
        self.__last_empty_position_on_column[column-1] -= 1
        self.__update_bitboard(column-1, player_piece)


    def __update_bitboard(self, column: int, player_piece: int):
        """
        Updates the bitboard of the object (the bitboard helps the game to efficiently codify all of the game states into one long binary number)
        :param column: The column into which the player piece was dropped
        :param player_piece: 1 or 2, designating the player's piece (1 for player 1, 2 for player 2)
        :return: None
        """

        # We flip the first 1 from the column designated for the last empty space on the board
        row_position = self.__last_empty_position_on_column[column] # The row_position is now on the updated last empty pos in the col
        self.__aggregate_bitboard ^= (1 << (column*7 + 5 - (row_position+1)))

        if player_piece == 1:
            # The first player's piece gets recorded into their bitboard, but also into the aggregate one
            self.__aggregate_bitboard |= (1 << (column*7 + 5 - (row_position+1)))
            self.__player_1_bitboard |= (1 << (column*7 + 5 - (row_position+1)))
        elif player_piece == 2:
            # The second player's piece gets recorded only into their bitboard (the aggregate stores it as 0, so nothing changes)
            self.__player_2_bitboard |= (1 << (column*7 + 5 - (row_position+1)))

        # We put the one to the updated last empty pos in the col (the one above)
        self.__aggregate_bitboard |= (1 << (column*7 + 5 - row_position))


    def __test_4_piece_column(self) -> int:
        """
        Checks if there's a sequence of 4 identical pieces in the columns
        :return: 1 if there's a sequence of 4 pieces belonging to player 1 in the columns, 2 for player 2, and 0 for no player
        """
        if self.__player_1_bitboard & (self.__player_1_bitboard >> 1) & (self.__player_1_bitboard >> 2) & (self.__player_1_bitboard >> 3) != 0:
            return 1
        if self.__player_2_bitboard & (self.__player_2_bitboard >> 1) & (self.__player_2_bitboard >> 2) & (self.__player_2_bitboard >> 3) != 0:
            return 2
        return 0

    def __test_4_piece_row(self) -> int:
        """
        Checks if there's a sequence of 4 identical pieces in the rows
        :return: 1 if there's a sequence of 4 pieces belonging to player 1 in the rows, 2 for player 2, and 0 for no player
        """
        if self.__player_1_bitboard & (self.__player_1_bitboard >> 7) & (self.__player_1_bitboard >> 14) & (self.__player_1_bitboard >> 21) != 0:
            return 1
        if self.__player_2_bitboard & (self.__player_2_bitboard >> 7) & (self.__player_2_bitboard >> 14) & (self.__player_2_bitboard >> 21) != 0:
            return 2
        return 0

    def __test_4_piece_diagonals(self) -> int:
        """
        Checks if there's a sequence of 4 identical pieces in one of the diagonals
        :return: 1 if there's a sequence of 4 pieces belonging to player 1 in the diagonals, 2 for player 2, and 0 for no player
        """

        # Main diagonals
        if self.__player_1_bitboard & (self.__player_1_bitboard >> 6) & (self.__player_1_bitboard >> 12) & (self.__player_1_bitboard >> 18) != 0:
            return 1
        if self.__player_2_bitboard & (self.__player_2_bitboard >> 6) & (self.__player_2_bitboard >> 12) & (self.__player_2_bitboard >> 18) != 0:
            return 2

        # Secondary diagonals
        if self.__player_1_bitboard & (self.__player_1_bitboard >> 8) & (self.__player_1_bitboard >> 16) & (self.__player_1_bitboard >> 24) != 0:
            return 1
        if self.__player_2_bitboard & (self.__player_2_bitboard >> 8) & (self.__player_2_bitboard >> 16) & (self.__player_2_bitboard >> 24) != 0:
            return 2

        return 0

    def test_win_conditions(self) -> int:
        """
        Calls all the 4-piece sequence checks to see if there's a winning condition
        :return: The number of the player who's winning or 0 if no player has won
        """
        column_check = self.__test_4_piece_column()
        row_check = self.__test_4_piece_row()
        diagonal_check = self.__test_4_piece_diagonals()
        if column_check != 0:
            return column_check
        if row_check != 0:
            return row_check
        if diagonal_check != 0:
            return diagonal_check
        return 0


    def check_bitboard_full(self) -> bool:
        """
        Checks if the bitboard is full, therefore checks if the whole GameGrid is full
        :return: True if the bitboard is full, False otherwise
        """
        full_bitboard = 0b1000000100000010000001000000100000010000001000000
        # isolating the "top" bits
        first_col = self.__aggregate_bitboard & (1<<6)
        second_col = self.__aggregate_bitboard & (1<<13)
        third_col = self.__aggregate_bitboard & (1<<20)
        fourth_col = self.__aggregate_bitboard & (1<<27)
        fifth_col = self.__aggregate_bitboard & (1<<34)
        sixth_col = self.__aggregate_bitboard & (1<<41)
        seventh_col = self.__aggregate_bitboard & (1<<48)
        aggregate_bitboard_top = first_col | second_col | third_col | fourth_col | fifth_col | sixth_col | seventh_col
        if aggregate_bitboard_top == full_bitboard:
            return True
        return False

    def check_col_full(self, col: int) -> bool:
        """
        Checks if an individual column is full (used by the AI's minimax algorithm)
        :param col: The column we want to check
        :return: True if the column is full, False otherwise
        """
        if self.__last_empty_position_on_column[col] == -1:
            return True
        return False

    def remove_piece(self, col: int):
        """
        Removes the topmost piece of a specified column, and updates the bitboards of the GameGrid (used by minimax to allow backtracking)
        :param col: The column from which we want to remove the topmost piece
        :return: None
        """
        self.__aggregate_bitboard ^= (1 << (col*7 + 5 - (self.__last_empty_position_on_column[col])))
        self.__last_empty_position_on_column[col] += 1

        row_position = self.__last_empty_position_on_column[col]
        if self.__data[row_position][col] == 1:
            self.__player_1_bitboard ^= (1 << (col*7 + 5 - row_position))
        elif self.__data[row_position][col] == 2:
            self.__player_2_bitboard ^= (1 << (col*7 + 5 - row_position))

        self.__data[row_position][col] = 0
        self.__aggregate_bitboard |= (1 << (col*7 + 5 - row_position))

    def get_bitboard(self) -> int:
        """
        :return: Returns the aggregate bitboard of the GameGrid (used by minimax to save game states into the transposition table)
        """
        return self.__aggregate_bitboard

    def check_game_over(self) -> bool:
        """
        Checks if no more moves are possible or if a player has won
        :return: True if the game is over, False otherwise
        """
        if self.check_bitboard_full() or self.test_win_conditions() != 0:
            return True
        return False

    def count_pieces_of_player(self, player: int) -> int:
        """
        Counts how many pieces of the specified player are on the board (used by minimax, to calculate scores)
        :param player: 1 or 2, depending which player's pieces we want to calculate
        :return: The number of pieces of the specified player on the board
        """
        count = 0
        for i in range(self.__NUMBER_OF_ROWS):
            for j in range(self.__NUMBER_OF_COLUMNS):
                if self.__data[i][j] == player:
                    count += 1
        return count

    def count_sequences_of_player_pieces(self, player: int) -> tuple:
        """
        Counts how many 2-piece and
        :param player:
        :return:
        """
        number_of_two_disk_sequences = 0
        number_of_three_disk_sequences = 0

        if player == 1:
            if self.__player_1_bitboard & (self.__player_1_bitboard >> 1) != 0:
                number_of_two_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 1)).bit_count()

            if self.__player_1_bitboard & (self.__player_1_bitboard >> 7) != 0:
                number_of_two_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 7)).bit_count()

            if self.__player_1_bitboard & (self.__player_1_bitboard >> 6) != 0:
                number_of_two_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 6)).bit_count()

            if self.__player_1_bitboard & (self.__player_1_bitboard >> 8) != 0:
                number_of_two_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 8)).bit_count()


            if self.__player_1_bitboard & (self.__player_1_bitboard >> 1) & (self.__player_1_bitboard >> 2) != 0:
                number_of_three_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 1) & (self.__player_1_bitboard >> 2)).bit_count()

            if self.__player_1_bitboard & (self.__player_1_bitboard >> 7) & (self.__player_1_bitboard >> 14) != 0:
                number_of_three_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 7) & (self.__player_1_bitboard >> 14)).bit_count()

            if self.__player_1_bitboard & (self.__player_1_bitboard >> 6) & (self.__player_1_bitboard >> 12) != 0:
                number_of_three_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 6) & (self.__player_1_bitboard >> 12)).bit_count()

            if self.__player_1_bitboard & (self.__player_1_bitboard >> 8) & (self.__player_1_bitboard >> 16) != 0:
                number_of_three_disk_sequences += (self.__player_1_bitboard & (self.__player_1_bitboard >> 8) & (self.__player_1_bitboard >> 16)).bit_count()

        elif player == 2:
            if self.__player_2_bitboard & (self.__player_2_bitboard >> 1) != 0:
                number_of_two_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 1)).bit_count()

            if self.__player_2_bitboard & (self.__player_2_bitboard >> 7) != 0:
                number_of_two_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 1)).bit_count()

            if self.__player_2_bitboard & (self.__player_2_bitboard >> 6) != 0:
                number_of_two_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 1)).bit_count()

            if self.__player_2_bitboard & (self.__player_2_bitboard >> 8) != 0:
                number_of_two_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 1)).bit_count()


            if self.__player_2_bitboard & (self.__player_2_bitboard >> 1) & (self.__player_2_bitboard >> 2) != 0:
                number_of_three_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 1) & (self.__player_2_bitboard >> 2)).bit_count()

            if self.__player_2_bitboard & (self.__player_2_bitboard >> 7) & (self.__player_2_bitboard >> 14) != 0:
                number_of_three_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 7) & (self.__player_2_bitboard >> 14)).bit_count()

            if self.__player_2_bitboard & (self.__player_2_bitboard >> 6) & (self.__player_2_bitboard >> 12) != 0:
                number_of_three_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 6) & (self.__player_2_bitboard >> 12)).bit_count()

            if self.__player_2_bitboard & (self.__player_2_bitboard >> 8) & (self.__player_2_bitboard >> 16) != 0:
                number_of_three_disk_sequences += (self.__player_2_bitboard & (self.__player_2_bitboard >> 8) & (self.__player_2_bitboard >> 16)).bit_count()

        return number_of_two_disk_sequences, number_of_three_disk_sequences

    def __str__(self):
        t = Texttable()
        for row in range(self.__NUMBER_OF_ROWS):
            row_spaces = [' ' for i in range(self.__NUMBER_OF_COLUMNS)]
            for col in range(self.__NUMBER_OF_COLUMNS):
                letter = ' '
                if self.__data[row][col] == 1:
                    letter = 'X'
                elif self.__data[row][col] == 2:
                    letter = 'O'

                row_spaces[col] = letter
            t.add_row(row_spaces)
        return t.draw()