import torch
import torch.nn as nn
import torch.optim as optim
import random
import numpy as np
from board import Board   # your existing board class

# ============================================================
# 1. Neural Network Model
# ============================================================
class NN(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(
            nn.Linear(9, 54),
            nn.ReLU(),
            nn.Linear(54, 27),
            nn.ReLU(),
            nn.Linear(27, 9)
        )

    def forward(self, x, mask=None):
        x = self.model(x)
        if mask is not None:
            # Mask illegal moves (set them to very negative values)
            x[mask == 0] = -float('inf')
        # Softmax converts scores to move probabilities
        return torch.softmax(x, dim=-1)


# ============================================================
# 2. Random Opponent
# ============================================================
def random_bot_move(board_state):
    available = [i for i in range(9) if board_state[i] == 0]
    return random.choice(available)


# ============================================================
# 3. Minimax Opponent
# ============================================================
def get_reward(winner, current_player):
    if winner == current_player:
        return 100.0   # win
    elif winner == 0:
        return 10.0    # draw
    elif winner is None:
        return 0.0     # ongoing
    else:
        return -100.0  # lose

def minimax(board, depth, is_maximizing, alpha, beta):
    winner = board.check_winner()
    if winner is not None or board.is_full():
        # Assign utility values
        if winner == 1:      # NN wins
            return 100 - depth
        elif winner == -1:   # Opponent wins
            return depth - 100
        else:
            return 0  # draw

    if is_maximizing:
        best_score = -float('inf')
        for move in range(9):
            if board.board[move] == 0:
                board.make_move(move)
                score = minimax(board, depth + 1, False, alpha, beta)
                board.undo_move(move)
                best_score = max(score, best_score)
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break
        return best_score
    else:
        best_score = float('inf')
        for move in range(9):
            if board.board[move] == 0:
                board.make_move(move)
                score = minimax(board, depth + 1, True, alpha, beta)
                board.undo_move(move)
                best_score = min(score, best_score)
                beta = min(beta, best_score)
                if beta <= alpha:
                    break
        return best_score


def minimax_move(board):
    """Returns the best move for the opponent (X = -1)."""
    best_score = float('inf')
    best_move = None
    for move in range(9):
        if board.board[move] == 0:
            board.make_move(move)
            score = minimax(board, 0, True, -float('inf'), float('inf'))
            board.undo_move(move)
            if score < best_score:
                best_score = score
                best_move = move
    return best_move


# ============================================================
# 4. Self-play Episode
# ============================================================
def play_game(model, opponent="minimax", epsilon=0.1, device="cpu"):
    board = Board()
    log_probs = []
    rewards = []

    current_player = 1  # 1 = NN, -1 = Opponent

    while True:
        state = board.get_state()  # shape (9,)
        state_tensor = torch.tensor(state, dtype=torch.float32).to(device)
        mask = torch.tensor([1 if s == 0 else 0 for s in state], dtype=torch.float32).to(device)

        if current_player == 1:  # NN's turn
            probs = model(state_tensor, mask)
            probs_np = probs.detach().cpu().numpy()

            # Epsilon-greedy: random move or pick best move
            if random.random() < epsilon:
                move = random.choice([i for i in range(9) if state[i] == 0])
            else:
                move = int(np.argmax(probs_np))

            log_prob = torch.log(probs[move] + 1e-8)
            log_probs.append(log_prob)
            success = board.make_move(move)
            assert success, f"Illegal move attempted: {move}"

        else:  # Opponent's turn
            if opponent == "random":
                move = random_bot_move(state)
            elif opponent == "minimax":
                move = minimax_move(board)
            board.make_move(move)

        winner = board.check_winner()
        if winner is not None or board.is_full():
            r = get_reward(winner, current_player=1)
            rewards.append(r)
            break

        current_player *= -1  # switch turns

    # Optional step penalty
    rewards = [r - 1 for r in rewards]  # mild incentive for shorter games
    return log_probs, rewards


# ============================================================
# 5. Training Loop
# ============================================================
def train_model(
    num_generations=200,
    games_per_gen=500,
    epsilon_start=0.3,
    epsilon_decay=0.99,
    save_interval=20,
    device="cpu"
):
    model = NN().to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    epsilon = epsilon_start

    for gen in range(1, num_generations + 1):
        total_reward = 0

        for _ in range(games_per_gen):
            log_probs, rewards = play_game(model, opponent="minimax", epsilon=epsilon, device=device)
            # Policy gradient update
            if log_probs:
                G = sum(rewards)  # total return for this episode
                loss = -torch.stack(log_probs).sum() * G

                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                total_reward += G

        epsilon *= epsilon_decay  # slowly reduce exploration

        avg_reward = total_reward / games_per_gen
        print(f"Gen {gen}: avg_reward={avg_reward:.2f}, epsilon={epsilon:.3f}")

        # Save model periodically
        if gen % save_interval == 0:
            torch.save(model.state_dict(), f"saved_models/gen_{gen}.pt")
            print(f"Saved model for generation {gen}")

    print("Training complete!")


# ============================================================
# 6. Entry Point
# ============================================================
if __name__ == "__main__":
    train_model()
