from board import Board
from opponents import opponent_move
import json
import random

def pick_move(board_state, matchbox):
    options = matchbox[board_state]
    beads = list(options.keys())
    weights = list(options.values())

    return random.choices(beads, weights, k=1)[0]

def update_beads(board_state, matchbox, result, me, picked_move):
    beads = matchbox[board_state][picked_move]
    if result == me:
        matchbox[board_state][picked_move] = min(beads + 2, 30)
    elif result == -(me):
        matchbox[board_state][picked_move] = max(beads - 1, 1)
    else:
        matchbox[board_state][picked_move] = min(beads + 1, 30)

def menace_train(me = 1, episodes = 10000, opponent = "random"):
    board = Board()
    side = {1: 'X', -1: 'O'}
    matchbox = json.load(open(f"menace_saves//gen0_{side[me]}.json","r"))

    for episode in range(episodes):
        print(f"Episode{episode}")
        board.reset()
        moves_history = []

        while True:
            cur_state = str(board.get_state())
        
            if board.current_player == me:
                picked_move = pick_move(cur_state, matchbox)
            else:
                picked_move = opponent_move(board.get_state(), opponent)

            board.make_move(int(picked_move))
            board.switch_player()
            result = board.check_winner()

            if board.current_player == -me:
                moves_history.append((cur_state, picked_move))

            if result is not None:
                for state, move in moves_history:
                    try:
                        update_beads(state, matchbox, result, me, move)
                    except KeyError:
                        continue
                board.reset()
                break
        
        if (episode + 1) % 1000000 == 0:
            with open(f"menace_saves//gen1_{side[me]}.json","w") as f:
                json.dump(matchbox, f)
            print(f"Saved gen1 for {side[me]}")


def menace_duel(episodes = 10000):
    global ep_count, counter1, counter2
    board = Board()
    
    matchbox1 = json.load(open(f"menace_saves//gen{counter1 - 1}_X.json","r"))
    matchbox2 = json.load(open(f"menace_saves//gen{counter2 - 1}_O.json","r"))

    for episode in range(episodes):
        print(f"Episode{episode}")
        board.reset()
        moves_history2 = []
        moves_history1 = []

        while True:
            cur_state = str(board.get_state())
        
            if board.current_player == 1:
                picked_move = pick_move(cur_state, matchbox1)
            else:
                picked_move = pick_move(cur_state, matchbox2)

            board.make_move(int(picked_move))
            board.switch_player()
            result = board.check_winner()

            if board.current_player == 1:
                moves_history2.append((cur_state, picked_move))
            else:
                moves_history1.append((cur_state, picked_move))
            

            if result is not None:
                for state, move in moves_history1:
                    try:
                        update_beads(state, matchbox1, result, 1, move)
                    except KeyError:
                        continue
                for state, move in moves_history2:
                    try:
                        update_beads(state, matchbox2, result, -1, move)
                    except KeyError:
                        continue
                board.reset()
                break
        
        if ep_count == 0 or (ep_count + 1) % 30 == 0:
            with open(f"menace_saves//gen{counter1}_X.json","w") as f:
                json.dump(matchbox1, f)
            with open(f"menace_saves//gen{counter2}_O.json","w") as f:
                json.dump(matchbox2, f)
            print(f"Saved gen{counter1} for X")
            print(f"Saved gen{counter2} for O")
            counter1 += 1
            counter2 += 1
        ep_count += 1

def menace_arc(me = 1):
    board = Board()
    side = {1: 'X', -1: 'O'}
    matchbox = json.load(open(f"menace_saves//gen1_{side[me]}.json","r"))
    count = 1

    for episode in matchbox:
        print(f"Episode {count}/{len(matchbox)} for {side[me]}")
        count+=1

        for _ in range(5000):
            board.reset()
            board.board = json.loads(episode)
            board.current_player = me
            moves_history = []

            while True:
                cur_state = str(board.get_state())

                if board.current_player == me:
                    picked_move = pick_move(cur_state, matchbox)
                else:
                    picked_move = opponent_move(board.get_state(), "minimax")

                board.make_move(int(picked_move))
                board.switch_player()
                result = board.check_winner()

                if board.current_player == me:
                    moves_history.append((cur_state, picked_move))

                if result is not None:
                    for state, move in moves_history:
                        try:
                            update_beads(state, matchbox, result, me, move)
                        except KeyError:
                            continue
                    board.reset()
                    break
        
    with open(f"menace_saves//gen2_{side[me]}.json","w") as f:
        json.dump(matchbox, f)
        print(f"Saved gen2 for {side[me]}")

if __name__ == "__main__":
    menace_train(me = 1, episodes = 1000000, opponent = "random")

    menace_train(me = -1, episodes = 1000000, opponent = "random")

    #menace_arc(me = 1)

    #menace_arc(me = -1)