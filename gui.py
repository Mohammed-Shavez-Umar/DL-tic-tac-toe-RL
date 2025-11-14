import pygame
import sys
from board import Board
from load_menace import load_generation, pick_move
import time

def animate_symbol(symbol, x, y, color):
    start_time = time.time()
    duration = 0.3  # seconds
    steps = 15
    for i in range(1, steps + 1):
        progress = i / steps
        if symbol == 'X':
            # draw both diagonals progressively
            pygame.draw.line(screen, color,
                             (x - CELL_SIZE//3, y - CELL_SIZE//3),
                             (x - CELL_SIZE//3 + CELL_SIZE//1.5*progress,
                              y - CELL_SIZE//3 + CELL_SIZE//1.5*progress),
                             6)
            pygame.draw.line(screen, color,
                             (x + CELL_SIZE//3, y - CELL_SIZE//3),
                             (x + CELL_SIZE//3 - CELL_SIZE//1.5*progress,
                              y - CELL_SIZE//3 + CELL_SIZE//1.5*progress),
                             6)
        elif symbol == 'O':
            # draw a gradually increasing arc
            pygame.draw.arc(screen, color,
                            (x - CELL_SIZE//3, y - CELL_SIZE//3, CELL_SIZE//1.5, CELL_SIZE//1.5),
                            0, progress * 2 * 3.14159, 6)
        pygame.display.flip()
        pygame.time.wait(int(duration * 1000 / steps))

pygame.init()

# --- constants ---
WIDTH, HEIGHT = 600, 700
LINE_WIDTH = 8
GRID_SIZE = 3
CELL_SIZE = WIDTH // GRID_SIZE
BG_COLOR = (255, 224, 196)      # #FFE0C4
GRID_COLOR = (173, 110, 91)     # #AD6E5B
PLAYER_COLOR = (62, 193, 97)    # #3EC161
MENACE_COLOR = (193, 62, 62)    # #C13E3E
DRAW_COLOR = (193, 178, 62)     # #C1B23E
FONT = pygame.font.Font(None, 60)
SMALL_FONT = pygame.font.Font(None, 36)

threshold = 2
RESULT_HISTORY = []

# --- setup ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tic-tac-toe RL")

board = Board()
gen = 0
wins = {'player': 0, 'menace': 0, 'draw': 0}
games_played = 0
side = 'X'  # MENACE plays X for simplicity
matchbox = load_generation(gen)

def draw_grid():
    screen.fill(BG_COLOR)
    # draw grid lines
    for i in range(1, GRID_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, GRID_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, WIDTH), LINE_WIDTH)
    
    # draw symbols
    for idx, val in enumerate(board.board):
        x, y = idx % 3, idx // 3
        center = (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)
        if val == 1:
            text = FONT.render('X', True, PLAYER_COLOR)
            rect = text.get_rect(center=center)
            screen.blit(text, rect)
        elif val == -1:
            text = FONT.render('O', True, MENACE_COLOR)
            rect = text.get_rect(center=center)
            screen.blit(text, rect)
    
    # draw scoreboard + gen
    pygame.draw.rect(screen, BG_COLOR, (0, WIDTH, WIDTH, 100))
    # Render each text part as a Surface
    text_parts = [
        SMALL_FONT.render("Level: ", True, GRID_COLOR),
        SMALL_FONT.render(str(gen + 1), True, DRAW_COLOR),
        SMALL_FONT.render(" | Player: ", True, GRID_COLOR),
        SMALL_FONT.render(str(wins['player']), True, PLAYER_COLOR),
        SMALL_FONT.render(" | Bot: ", True, GRID_COLOR),
        SMALL_FONT.render(str(wins['menace']), True, MENACE_COLOR),
        SMALL_FONT.render(" | Draw: ", True, GRID_COLOR),
        SMALL_FONT.render(str(wins['draw']), True, DRAW_COLOR),
    ]

    # Draw them one after another
    x = 30
    y = WIDTH + 20  # below the grid
    for part in text_parts:
        screen.blit(part, (x, y))
        x += part.get_width()  # move the x-position forward

    draw_result_history()

    pygame.display.flip()

def reset_game():
    global games_played, gen, matchbox
    board.reset()
    games_played += 1
    if games_played % threshold == 0 and gen < 3:
        gen += 1
        matchbox = load_generation(gen)

def menace_move():
    cur_state = str(board.get_state())
    move = pick_move(cur_state, matchbox)
    board.make_move(int(move))
    return int(move)

def highlight_winner(board,color):
    winning_combos = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # cols
        (0, 4, 8), (2, 4, 6)              # diagonals
    ]
    for line in winning_combos:
        if board[line[0]] + board[line[1]] + board[line[2]] == 3 or board[line[0]] + board[line[1]] + board[line[2]] == -3:
            winner_line = line
            break
    for idx in winner_line:
        row, col = divmod(idx, 3)
        rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, color, rect, 8)

def gray_out_board():
    overlay = pygame.Surface((WIDTH, WIDTH))
    overlay.set_alpha(140)
    overlay.fill(BG_COLOR)
    screen.blit(overlay, (0, 0))

def draw_result_history():
    cell = 20
    margin = 5
    gap = 10
    start_x = 40
    start_y = WIDTH + 60

    x = start_x
    for i, result in enumerate(RESULT_HISTORY):
        if i % threshold == 0:
            x += gap
        color = PLAYER_COLOR if result == 'player' else MENACE_COLOR if result == 'menace' else DRAW_COLOR
        pygame.draw.rect(screen, color, (x, start_y, cell, cell))
        x += cell + margin

# --- main loop ---
running = True
draw_grid()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            col = x // CELL_SIZE
            row = y // CELL_SIZE
            idx = row * 3 + col

            # player move
            if board.board[idx] == 0 and board.check_winner() is None:
                board.make_move(idx)
                
                animate_symbol('X', col * CELL_SIZE + CELL_SIZE // 2, row * CELL_SIZE + CELL_SIZE // 2, PLAYER_COLOR)
                board.switch_player()
                #draw_grid()

                pygame.display.flip()
                pygame.time.wait(400)

                # menace move (if game not over)
                if board.check_winner() is None:
                    menace_idx = menace_move()
                    m_row, m_col = divmod(menace_idx, 3)

                    animate_symbol('O', m_col * CELL_SIZE + CELL_SIZE // 2, m_row * CELL_SIZE + CELL_SIZE // 2, MENACE_COLOR)

                    board.switch_player()
                    #draw_grid()

                result = board.check_winner()
                if result is not None:
                    if result == 1:
                        wins['player'] += 1
                        highlight_winner(board.board, PLAYER_COLOR)
                        RESULT_HISTORY.append('player')
                    elif result == -1:
                        wins['menace'] += 1
                        highlight_winner(board.board, MENACE_COLOR)
                        RESULT_HISTORY.append('menace')
                    else:
                        wins['draw'] += 1
                        gray_out_board()
                        RESULT_HISTORY.append('draw')
                    
                    pygame.display.flip()
                    pygame.time.wait(1500)  # pause before next round

                    reset_game()
                    draw_grid()