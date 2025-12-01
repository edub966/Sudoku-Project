import sys
import pygame

from board import Board, GRID_POS_X, GRID_POS_Y, CELL_SIZE, GRID_SIZE

# Global fonts (initialized in main())
TITLE_FONT = None
SUBTITLE_FONT = None
BUTTON_FONT = None
INFO_FONT = None

WIDTH = 700
HEIGHT = 800

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_GRAY = (220, 220, 220)
DARK_GRAY = (100, 100, 100)
BLUE = (50, 100, 200)
RED = (200, 50, 50)
GREEN = (50, 160, 60)


def draw_button(screen, rect, text, color=BLUE, text_color=WHITE):
    pygame.draw.rect(screen, color, rect, border_radius=8)
    pygame.draw.rect(screen, BLACK, rect, 2, border_radius=8)
    label = BUTTON_FONT.render(text, True, text_color)
    label_rect = label.get_rect(center=rect.center)
    screen.blit(label, label_rect)


def draw_start_screen(screen):
    screen.fill(WHITE)

    title = TITLE_FONT.render("Sudoku", True, BLACK)
    title_rect = title.get_rect(center=(WIDTH // 2, 150))
    screen.blit(title, title_rect)

    subtitle = SUBTITLE_FONT.render("Select Difficulty", True, BLACK)
    subtitle_rect = subtitle.get_rect(center=(WIDTH // 2, 230))
    screen.blit(subtitle, subtitle_rect)

    # Difficulty buttons
    easy_rect = pygame.Rect(WIDTH // 2 - 100, 280, 200, 50)
    med_rect = pygame.Rect(WIDTH // 2 - 100, 350, 200, 50)
    hard_rect = pygame.Rect(WIDTH // 2 - 100, 420, 200, 50)

    draw_button(screen, easy_rect, "Easy")
    draw_button(screen, med_rect, "Medium")
    draw_button(screen, hard_rect, "Hard")

    # Small info text
    info = INFO_FONT.render("Click a difficulty to start", True, DARK_GRAY)
    info_rect = info.get_rect(center=(WIDTH // 2, 500))
    screen.blit(info, info_rect)

    return {
        "easy": easy_rect,
        "medium": med_rect,
        "hard": hard_rect
    }


def draw_game_screen(screen, board, buttons):
    screen.fill(WHITE)

    # Title
    title = SUBTITLE_FONT.render("Sudoku Game", True, BLACK)
    title_rect = title.get_rect(center=(WIDTH // 2, 60))
    screen.blit(title, title_rect)

    # Draw board
    if board:
        board.draw()

    # Draw buttons under the grid
    for name, rect in buttons.items():
        if name == "reset":
            draw_button(screen, rect, "Reset", color=BLUE)
        elif name == "restart":
            draw_button(screen, rect, "Restart", color=GREEN)
        elif name == "exit":
            draw_button(screen, rect, "Exit", color=RED)

    # Instructions
    lines = [
        "Controls:",
        "Click a cell to select.",
        "Type 1-9 to sketch, Enter to place.",
        "Backspace/Delete clears your entry.",
        "Arrow keys move selection."
    ]
    y = GRID_POS_Y + GRID_SIZE + 80
    for line in lines:
        text = INFO_FONT.render(line, True, BLACK)
        screen.blit(text, (WIDTH // 2 - 200, y))
        y += 24


def draw_end_screen(screen, board, status):
    screen.fill(WHITE)

    if board:
        board.draw()

    if status == "won":
        msg = "Congratulations! You solved it!"
        color = GREEN
    else:
        msg = "Board full, but incorrect. Game Over."
        color = RED

    label = SUBTITLE_FONT.render(msg, True, color)
    label_rect = label.get_rect(center=(WIDTH // 2, 70))
    screen.blit(label, label_rect)

    restart_rect = pygame.Rect(WIDTH // 2 - 110, GRID_POS_Y + GRID_SIZE + 40, 220, 50)
    exit_rect = pygame.Rect(WIDTH // 2 - 110, GRID_POS_Y + GRID_SIZE + 110, 220, 50)

    draw_button(screen, restart_rect, "Play Again", color=BLUE)
    draw_button(screen, exit_rect, "Exit", color=RED)

    return {
        "restart": restart_rect,
        "exit": exit_rect
    }


def main():
    global TITLE_FONT, SUBTITLE_FONT, BUTTON_FONT, INFO_FONT

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sudoku")

    # Fonts
    TITLE_FONT = pygame.font.SysFont("arial", 64, bold=True)
    SUBTITLE_FONT = pygame.font.SysFont("arial", 32, bold=True)
    BUTTON_FONT = pygame.font.SysFont("arial", 24, bold=True)
    INFO_FONT = pygame.font.SysFont("arial", 18)

    clock = pygame.time.Clock()

    state = "start"   # "start", "playing", "won", "lost"
    board = None

    # Predefine game buttons (positions relative to grid)
    reset_rect = pygame.Rect(WIDTH // 2 - 250, GRID_POS_Y + GRID_SIZE + 20, 150, 50)
    restart_rect = pygame.Rect(WIDTH // 2 - 75, GRID_POS_Y + GRID_SIZE + 20, 150, 50)
    exit_rect = pygame.Rect(WIDTH // 2 + 100, GRID_POS_Y + GRID_SIZE + 20, 150, 50)

    game_buttons = {
        "reset": reset_rect,
        "restart": restart_rect,
        "exit": exit_rect
    }

    start_buttons = {}
    end_buttons = {}

    running = True
    while running:
        clock.tick(60)

        # Draw appropriate screen
        if state == "start":
            start_buttons = draw_start_screen(screen)
        elif state == "playing":
            draw_game_screen(screen, board, game_buttons)
        elif state in ("won", "lost"):
            end_buttons = draw_end_screen(screen, board, state)

        pygame.display.flip()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Mouse clicks
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos

                if state == "start":
                    # Difficulty selection
                    if start_buttons["easy"].collidepoint(mouse_pos):
                        board = Board(WIDTH, HEIGHT, screen, "easy")
                        board.select(0, 0)
                        state = "playing"
                    elif start_buttons["medium"].collidepoint(mouse_pos):
                        board = Board(WIDTH, HEIGHT, screen, "medium")
                        board.select(0, 0)
                        state = "playing"
                    elif start_buttons["hard"].collidepoint(mouse_pos):
                        board = Board(WIDTH, HEIGHT, screen, "hard")
                        board.select(0, 0)
                        state = "playing"

                elif state == "playing":
                    # Click on board
                    if board:
                        pos = board.click(*mouse_pos)
                        if pos:
                            row, col = pos
                            board.select(row, col)
                        else:
                            # Check for button clicks
                            if game_buttons["reset"].collidepoint(mouse_pos):
                                board.reset_to_original()
                            elif game_buttons["restart"].collidepoint(mouse_pos):
                                board = None
                                state = "start"
                            elif game_buttons["exit"].collidepoint(mouse_pos):
                                running = False

                elif state in ("won", "lost"):
                    if end_buttons["restart"].collidepoint(mouse_pos):
                        board = None
                        state = "start"
                    elif end_buttons["exit"].collidepoint(mouse_pos):
                        running = False

            # Keyboard input during gameplay
            if state == "playing" and event.type == pygame.KEYDOWN and board is not None:
                # Number keys for sketch
                if pygame.K_1 <= event.key <= pygame.K_9:
                    value = event.key - pygame.K_0
                    board.sketch(value)

                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if board.selected_cell:
                        r, c = board.selected_cell
                        cell = board.cells[r][c]
                        if cell.sketched_value != 0 and not cell.is_original:
                            board.place_number(cell.sketched_value)
                            # If board is full, check correctness
                            if board.is_full():
                                if board.check_board():
                                    state = "won"
                                else:
                                    state = "lost"

                elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                    board.clear()

                # Arrow keys to move selection
                elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    if board.selected_cell:
                        r, c = board.selected_cell
                    else:
                        r, c = 0, 0

                    if event.key == pygame.K_UP and r > 0:
                        r -= 1
                    elif event.key == pygame.K_DOWN and r < 8:
                        r += 1
                    elif event.key == pygame.K_LEFT and c > 0:
                        c -= 1
                    elif event.key == pygame.K_RIGHT and c < 8:
                        c += 1

                    board.select(r, c)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
