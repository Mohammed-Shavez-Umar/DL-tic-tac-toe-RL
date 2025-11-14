import json
import random

def load_generation(gen_num):
    with open(f"menace_saves/gen{gen_num}.json", "r") as f:
        return json.load(f)

def pick_move(board_state, matchbox):
    options = matchbox.get(board_state)
    if not options:
        # fallback: random move
        return str(random.choice([i for i in range(9) if board_state[i] == '0']))
    beads = list(options.keys())
    weights = list(options.values())
    return random.choices(beads, weights, k=1)[0]
