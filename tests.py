import unittest
from game_loop import GameInstance
from board import GameGrid, InvalidMoveException

class TestFunctionalities(unittest.TestCase):

    def test_place_piece(self):
        board = GameGrid()
        self.assertRaises(InvalidMoveException, board.place_piece, 2, 3)
        self.assertRaises(InvalidMoveException, board.place_piece, 0, 1)
        self.assertRaises(InvalidMoveException, board.place_piece, 0, 9)
        for _ in range(6):
            board.place_piece(2, 1)
        self.assertRaises(InvalidMoveException, board.place_piece, 2, 1)

    def test_full_board(self):
        board = GameGrid()
        game_instance = GameInstance(board)
        game_instance.set_human_player_order(1)
        for i in range(7):
            for _ in range(6):
                game_instance.player_move(i+1)
        self.assertTrue(game_instance.check_full_board())

    def test_column_win(self):
        board = GameGrid()
        game_instance = GameInstance(board)
        game_instance.set_human_player_order(1)
        game_instance.player_move(3)
        game_instance.player_move(3)
        game_instance.player_move(3)
        game_instance.player_move(4)
        game_instance.player_move(4)
        game_instance.player_move(4)
        game_instance.player_move(4)
        self.assertTrue(game_instance.check_win_condition())

    def test_row_win(self):
        board = GameGrid()
        game_instance = GameInstance(board)
        game_instance.set_human_player_order(1)
        game_instance.player_move(3)
        game_instance.player_move(4)
        game_instance.player_move(5)
        game_instance.player_move(3)
        game_instance.player_move(4)
        game_instance.player_move(5)
        game_instance.player_move(6)
        self.assertTrue(game_instance.check_win_condition())

    def test_diagonal_win(self):
        board = GameGrid()
        game_instance = GameInstance(board)
        game_instance.set_human_player_order(1)
        game_instance.player_move(3)
        game_instance.player_move(4)
        game_instance.player_move(5)
        game_instance.player_move(6)
        game_instance.player_move(3)
        game_instance.player_move(4)
        game_instance.player_move(5)
        game_instance.player_move(3)
        game_instance.player_move(4)
        game_instance.player_move(3)
        self.assertTrue(game_instance.check_win_condition())

    def test_bitboard(self):
        board = GameGrid()
        board.place_piece(2, 1)
        board.place_piece(2, 2)
        board.place_piece(3, 1)
        board.place_piece(4, 2)
        board.place_piece(5, 1)
        board.place_piece(5, 2)
        board.place_piece(2, 1)
        board.place_piece(6, 2)
        board.place_piece(1, 1)
        board.place_piece(5, 2)
        aggregate_bitboard_result = 0b0000001000001000010010000010000001100011010000011
        self.assertEqual(aggregate_bitboard_result, board.get_bitboard())

if __name__ == '__main__':
    unittest.main()