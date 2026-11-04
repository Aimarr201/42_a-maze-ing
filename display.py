"""Terminal (ASCII) display of the maze, with keyboard interaction.

The module is split in three layers, from the simplest to the one that
talks to the user:

1. ``build_canvas``: turns a ``Maze`` into a grid of "kinds" (wall,
   floor, path...). It knows nothing about colours, so it is easy to test.
"""
import os
import sys
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from mazegen.errors import MazeError
from mazegen.maze import Maze
from mazegen.solver import path_to_cells

WALL = "wall"
FLOOR = "floor"
PATH = "path"
ENTRY = "entry"
EXIT = "exit"
PATTERN = "pattern"

# Colour name -> 256-colour code, used as background colour.
COLORS: dict[str, int] = {
    "white": 255,
    "grey": 244,
    "blue": 27,
    "magenta": 129,
    "cyan": 45,
    "orange": 208,
    "pink": 213,
}
WALL_COLORS: list[str] = ["white", "grey", "blue", "magenta", "cyan"]
PATTERN_COLORS: list[str] = ["orange", "pink", "cyan", "white"]

# Fixed colours of the rest of the elements.
PATH_COLOR = 226  # yellow
ENTRY_COLOR = 40  # green
EXIT_COLOR = 196  # red

# What is drawn when the terminal has no colours (two characters each).
PLAIN_SYMBOLS: dict[str, str] = {
    WALL: "##",
    FLOOR: "  ",
    PATH: "..",
    ENTRY: "IN",
    EXIT: "EX",
    PATTERN: "%%",
}

RESET = "\033[0m"
CLEAR_SCREEN = "\033[H\033[J"
CURSOR_HOME = "\033[H"

MENU = (
    "[1] New maze  [2] Show/hide path  [3] Wall colour  "
    "[4] 42 colour  [5] Quit"
)


@dataclass
class RenderOptions:
    """What the user can change while looking at the maze.

    Attributes:
        show_path: Draw the shortest path.
        wall_color: Name of the colour of the walls (see ``COLORS``).
        pattern_color: Name of the colour of the "42" (see ``COLORS``).
        use_color: Use ANSI colours. If False, plain characters are used.
    """

    show_path: bool = False
    wall_color: str = "white"
    pattern_color: str = "orange"
    use_color: bool = True


def supports_color() -> bool:
    """Tell if the terminal can show colours (and the user wants them)."""
    return (
        sys.stdout.isatty()
        and "NO_COLOR" not in os.environ
        and os.environ.get("TERM") != "dumb"
    )

def build_canvas(maze: Maze, path: str = "") -> list[list[str]]:
    """Draw the maze on a grid of kinds (WALL, FLOOR, PATH, ...).

    Args:
        maze: The maze to draw.
        path: Shortest path as letters N, E, S, W. Empty to not draw it.

    Returns:
        ``canvas[row][column]`` with (2H + 1) rows and (2W + 1) columns.

    Raises:
        GenerationError: If ``path`` crosses a wall.
    """
    canvas = [
        [WALL] * (2 * maze.width + 1) for _ in range(2 * maze.height + 1)
    ]
    for y in range(maze.height):
        for x in range(maze.width):
            canvas[2 * y + 1][2 * x + 1] = FLOOR
            if x + 1 < maze.width and not maze.has_wall((x, y), "E"):
                canvas[2 * y + 1][2 * x + 2] = FLOOR
            if y + 1 < maze.height and not maze.has_wall((x, y), "S"):
                canvas[2 * y + 2][2 * x + 1] = FLOOR

    _draw_pattern(canvas, maze)
    if path:
        _draw_path(canvas, maze, path)
    canvas[2 * maze.entry[1] + 1][2 * maze.entry[0] + 1] = ENTRY
    canvas[2 * maze.exit[1] + 1][2 * maze.exit[0] + 1] = EXIT
    return canvas
