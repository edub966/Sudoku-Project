import pygame
import copy
from sudoku_generator import SudokuGenerator

# Constants for grid layout
GRID_POS_X = 60          # left margin of the grid
GRID_POS_Y = 120         # top margin of the grid
CELL_SIZE = 60           # size of each cell in pixels
GRID_SIZE = CELL_SIZE * 9

class Cell:
    def __init__(self, value, row, col, screen):
        """
        Represents a single cell in the Sudoku board.
        value: current committed value (0 if empty)
        row, col: indices in the board
        screen: pygame display surface
        """
        self.value = value
        self.sketched_value = 0
        self.row = row
        self.col = col
        self.screen = screen
        self.selected = False
        self.is_original = False  # True if value came from the initial puzzle (not user-entered)

    def set_cell_value(self, value):
        self.value = value

    def set_sketched_value(self, value):
        self.sketched_value = value

    def draw(self):
        """
        Draws this cell: outline + value or sketched value.
        Selected cell has a red border.
        """
        x = GRID_POS_X + self.col * CELL_SIZE
        y = GRID_POS_Y + self.row * CELL_SIZE

        # Background
        pygame.draw.rect(self.screen, (255, 255, 255), (x, y, CELL_SIZE, CELL_SIZE))

        # Borders
        if self.selected:
            color = (255, 0, 0)
            width = 3
        else:
            color = (0, 0, 0)
            width = 1
        pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE), width)

        # Fonts
        font_big = pygame.font.SysFont("arial", 40)
        font_small = pygame.font.SysFont("arial", 24)

        # Draw value or sketched value
        if self.value != 0:
            text = font_big.render(str(self.value), True, (0, 0, 0))
            text_rect = text.get_rect(center=(x + CELL_SIZE // 2, y + CELL_SIZE // 2))
            self.screen.blit(text, text_rect)
        elif self.sketched_value != 0:
            text = font_small.render(str(self.sketched_value), True, (150, 150, 150))
            text_rect = text.get_rect(topleft=(x + 5, y + 5))
            self.screen.blit(text, text_rect)


class Board:
    def __init__(self, width, height, screen, difficulty):
        """
        Represents an entire Sudoku board. Holds 81 Cell objects.

        width, height: screen dimensions
        screen: pygame display surface
        difficulty: "easy", "medium", or "hard"
        """
        self.width = width
        self.height = height
        self.screen = screen
        self.difficulty = difficulty

        # Map difficulty to number of removed cells
        diff_map = {
            "easy": 30,
            "medium": 40,
            "hard": 50
        }
        removed_cells = diff_map.get(difficulty, 40)

        # Use SudokuGenerator to create solution and puzzle
        generator = SudokuGenerator(9, removed_cells)
        generator.fill_values()

        # Deep copy of solved board
        solution = copy.deepcopy(generator.get_board())
        generator.remove_cells()
        puzzle = generator.get_board()

        self.solution = solution
        self.original_board = copy.deepcopy(puzzle)
        self.cells = []
        self.selected_cell = None  # (row, col) or None

        # Create Cell objects
        for r in range(9):
            row_cells = []
            for c in range(9):
                cell = Cell(puzzle[r][c], r, c, screen)
                if puzzle[r][c] != 0:
                    cell.is_original = True
                row_cells.append(cell)
            self.cells.append(row_cells)

    def draw(self):
        """
        Draws the Sudoku grid and all cells.
        """
        # Fill background behind grid area
        pygame.draw.rect(self.screen, (220, 220, 220), (GRID_POS_X - 4, GRID_POS_Y - 4, GRID_SIZE + 8, GRID_SIZE + 8))

        # Draw cells
        for r in range(9):
            for c in range(9):
                self.cells[r][c].draw()

        # Draw bold lines for 3x3 boxes
        for i in range(10):
            line_width = 3 if i % 3 == 0 else 1
            # Vertical
            x = GRID_POS_X + i * CELL_SIZE
            pygame.draw.line(self.screen, (0, 0, 0), (x, GRID_POS_Y), (x, GRID_POS_Y + GRID_SIZE), line_width)
            # Horizontal
            y = GRID_POS_Y + i * CELL_SIZE
            pygame.draw.line(self.screen, (0, 0, 0), (GRID_POS_X, y), (GRID_POS_X + GRID_SIZE, y), line_width)

    def select(self, row, col):
        """
        Marks the cell at (row, col) as selected.
        """
        # Clear previous selection
        for r in range(9):
            for c in range(9):
                self.cells[r][c].selected = False

        self.cells[row][col].selected = True
        self.selected_cell = (row, col)

    def click(self, x, y):
        """
        Given (x,y) coordinates on the screen, returns (row, col) of the
        corresponding cell if inside the grid, otherwise returns None.
        """
        if (x < GRID_POS_X or x > GRID_POS_X + GRID_SIZE or
                y < GRID_POS_Y or y > GRID_POS_Y + GRID_SIZE):
            return None

        col = (x - GRID_POS_X) // CELL_SIZE
        row = (y - GRID_POS_Y) // CELL_SIZE

        if 0 <= row < 9 and 0 <= col < 9:
            return (int(row), int(col))
        return None

    def clear(self):
        """
        Clears the value/sketched value of the currently selected cell
        IF it is not an original cell.
        """
        if not self.selected_cell:
            return
        row, col = self.selected_cell
        cell = self.cells[row][col]
        if not cell.is_original:
            cell.set_cell_value(0)
            cell.set_sketched_value(0)

    def sketch(self, value):
        """
        Sets the sketched value for the currently selected cell
        (if editable).
        """
        if not self.selected_cell:
            return
        row, col = self.selected_cell
        cell = self.cells[row][col]
        if not cell.is_original:
            cell.set_sketched_value(value)

    def place_number(self, value):
        """
        Commits value into the selected cell and clears its sketched value.
        """
        if not self.selected_cell:
            return
        row, col = self.selected_cell
        cell = self.cells[row][col]
        if not cell.is_original:
            cell.set_cell_value(value)
            cell.set_sketched_value(0)
            self.update_board()

    def reset_to_original(self):
        """
        Resets all cells to the original puzzle state.
        """
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                orig_val = self.original_board[r][c]
                cell.set_cell_value(orig_val)
                cell.set_sketched_value(0)

    def is_full(self):
        """
        Returns True if the board is full (no zeros), else False.
        """
        for r in range(9):
            for c in range(9):
                if self.cells[r][c].value == 0:
                    return False
        return True

    def update_board(self):
        """
        Updates internal representation of the board (if needed).
        Here, we just ensure cells are consistent; we can also store
        a direct 2D int list if desired.
        """
        # Not strictly necessary, but left for alignment with the spec.
        pass

    def find_empty(self):
        """
        Finds an empty cell (value == 0) and returns (row, col).
        If no empty cell exists, returns None.
        """
        for r in range(9):
            for c in range(9):
                if self.cells[r][c].value == 0:
                    return (r, c)
        return None

    def check_board(self):
        """
        Returns True if the board is solved correctly,
        i.e., matches the solution and is full.
        """
        if not self.is_full():
            return False

        for r in range(9):
            for c in range(9):
                if self.cells[r][c].value != self.solution[r][c]:
                    return False
        return True
