import random

def NN_move(board, matchbox):
    options = matchbox[board]
    beads = list(options.keys())
    weights = list(options.values())

    return random.choices(beads, weights, k=1)[0]






















#NN.py
import torch
import torch.nn as nn
import numpy as np

# ============================================================
# 1. Model definition (must match the one in train.py)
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
            x[mask == 0] = -float('inf')
        return torch.softmax(x, dim=-1)


# ============================================================
# 2. Load saved model weights
# ============================================================
def load_model(path="saved_models/menace.pkl", device="cpu"):
    model = NN().to(device)
    model.load_state_dict(torch.load(path, map_location=device))
    model.eval()
    return model


# ============================================================
# 3. Choose move given board state
# ============================================================
def NN_move1(board_state, model=None, device="cpu"):
    """
    board_state: list or np.array of length 9
        Example format: [0, 1, -1, 0, 1, 0, -1, 0, 0]
        where 1 = NN (O), -1 = human (X), 0 = empty

    Returns: best move index (0–8)
    """
    if model is None:
        model = load_model(device=device)

    state = torch.tensor(board_state, dtype=torch.float32).to(device)
    mask = torch.tensor([1 if s == 0 else 0 for s in board_state], dtype=torch.float32).to(device)

    with torch.no_grad():
        probs = model(state, mask)
        move = int(torch.argmax(probs).item())  # pick move with max probability

    return move


# ============================================================
# 4. Test manually (optional)
# ============================================================
if __name__ == "__main__":
    # Example empty board
    example_board = [0, 0, 0,
                     0, 0, 0,
                     0, 0, 0]
    model = load_model("saved_models/gen_100.pt")
    move = NN_move1(example_board, model)
    print(f"Model recommends move: {move}")