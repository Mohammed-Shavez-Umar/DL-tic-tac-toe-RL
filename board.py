import numpy as np

class Board:
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [0, 0, 0, 0, 0, 0, 0, 0, 0]
        self.current_player = 1  # 1 = X, -1 = O

    def make_move(self, position):
        if self.board[position] != 0:
            return False  # illegal move
        self.board[position] = self.current_player
        return True

    def switch_player(self):
        self.current_player *= -1

    def get_available_moves(self):
        return [i for i in range(9) if self.board[i] == 0]

    def check_winner(self):
        winning_combinations = [
            [0,1,2],
            [3,4,5],
            [6,7,8],
            [0,3,6],
            [1,4,7],
            [2,5,8],
            [0,4,8],
            [2,4,6]
        ]
        for combo in winning_combinations:
            total = self.board[combo[0]] + self.board[combo[1]] + self.board[combo[2]]
            if total == 3:
                return 1
            elif total == -3:
                return -1
        if self.is_full():
            return 0
        return None

    def get_state(self):
        return self.board

    def print_board(self):
        symbols = {1: 'X', -1: 'O', 0: ' '}
        grid = [symbols[v] for v in self.board]
        print(f"{grid[0]}|{grid[1]}|{grid[2]}\n-+-+-\n{grid[3]}|{grid[4]}|{grid[5]}\n-+-+-\n{grid[6]}|{grid[7]}|{grid[8]}\n")

    def is_full(self):
        for _ in self.board:
            if _ == 0:
                return False
        return True

    def undo_move(self,pos):
        self.board[pos] = 0
        self.current_player *= -1