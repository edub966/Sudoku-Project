# Sudoku (Python + pygame)

A playable 9×9 Sudoku game with Easy, Medium and Hard modes (30, 40 and 50 cells removed). Players select cells, sketch candidate numbers, place values, reset to the starting puzzle, and get a win or try-again screen when the board is full.

## My contribution

This started from a course project template that supplied the method stubs, docstrings and project structure, plus a generator outline adapted from a GeeksforGeeks article (credited in `sudoku_generator.py`). My commits (November 2025) added:

- `sudoku_generator.py`: implementations of the generator methods (row, column and box validity checks, diagonal box filling, backtracking fill, and cell removal).
- `board.py`: the `Cell` and `Board` classes for drawing, selection, sketching, placing, resetting and checking the board.
- `sudoku.py`: the pygame start, game and end screens and the main event loop.

## Run

```bash
pip install pygame
python sudoku.py
```

Click a cell (or move with the arrow keys), type 1–9 to sketch a value, press Enter to place it, and Backspace to clear it. Use the buttons under the board to reset, restart or exit.
