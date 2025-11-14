import random

def opponent_move(board, opponent):
    if opponent == "random":
        return random.choice([i for i in range(9) if board[i] == 0])
    else:
        return minimax_move(board)


def minimax_move(board):
    # Determine whose turn it is
    x_count = board.count(1)
    o_count = board.count(-1)
    current_player = 1 if x_count == o_count else -1

    best_score = float('-inf') if current_player == 1 else float('inf')
    best_move = None

    for move in [i for i in range(9) if board[i] == 0]:
        board[move] = current_player
        score = minimax(board, 0, False, current_player)
        board[move] = 0

        if current_player == 1:
            if score > best_score:
                best_score = score
                best_move = move
        else:
            if score < best_score:
                best_score = score
                best_move = move

    return best_move

def minimax(board, depth, is_maximizing, player):
    winner = check_winner(board)
    if winner is not None:
        # Return +1 for X win, -1 for O win, 0 for draw
        return winner

    available_moves = [i for i in range(9) if board[i] == 0]
    if not available_moves:
        return 0  # Draw

    if is_maximizing:
        best_score = float('-inf')
        for move in available_moves:
            board[move] = player
            score = minimax(board, depth + 1, False, player)
            board[move] = 0
            best_score = max(score, best_score)
        return best_score
    else:
        best_score = float('inf')
        for move in available_moves:
            board[move] = -player
            score = minimax(board, depth + 1, True, player)
            board[move] = 0
            best_score = min(score, best_score)
        return best_score

def check_winner(board):
    winning_combos = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # cols
        (0, 4, 8), (2, 4, 6)              # diagonals
    ]

    for a, b, c in winning_combos:
        if board[a] == board[b] == board[c] != 0:
            return board[a]  # 1 if X wins, -1 if O wins
    return None
