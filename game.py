from board import Board
from NN import NN_move
import json

board = Board()
matchbox = json.load(open(f"menace_saves//gen3_O.json","r"))

while True:
    board.print_board()
    if board.current_player == 1:
        pos = int(input("Select pos: "))
        while not board.make_move(pos):
            pos = int(input("Illegal move, select again: "))
        board.switch_player()
    else:
        move = NN_move(str(board.get_state()), matchbox)
        board.make_move(int(move))
        board.switch_player()
    result = board.check_winner()
    if result is not None:
        board.print_board()
        if result == 0:
            print("DRAW")
        elif result == 1:
            print("PLAYER WINS")
        else:
            print("COMPUTER WINS")
        board.reset()