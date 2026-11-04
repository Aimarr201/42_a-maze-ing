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
