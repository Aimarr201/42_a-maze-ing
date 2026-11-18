"""Terminal (ASCII) display of the maze.

The module is split in three layers, from the simplest to the one that
renders the final frame:

1. ``build_canvas``: turns a ``Maze`` into a grid of kinds (wall,
   floor, path...). It knows nothing about colours, so it is easy to test.
2. ``render_canvas`` and ``render_maze``: formats the canvas of kinds
   into strings using ANSI colors or plain symbols.
3. ``display_frame`` and ``animate_generation``: output complete frames
   to the terminal, including ANSI cursor control for smooth redraws.

Interactive input and the main event loop live in ``menu.py``.
"""
import os
import sys
import time
from dataclasses import dataclass

from mazegen.generator import generate, generate_steps
from mazegen.maze import ALL_WALLS, Maze
from mazegen.solver import path_to_cells

WALL = "wall"
FLOOR = "floor"
PATH = "path"
ENTRY = "entry"
EXIT = "exit"
PATTERN = "pattern"

COLORS: dict[str, int] = {
    "yellow": 226,
    "white": 255,
    "grey": 244,
    "blue": 27,
    "magenta": 129,
    "cyan": 45,
    "orange": 208,
    "pink": 213,
}


def get_next_color(
    current_color: str,
    used_colors: set[str] | list[str] | tuple[str, ...],
    palette: list[str] | None = None,
) -> str:
    """Find the next available color after a specified current color.

    The search wraps from the end of the palette to its beginning and visits
    every available entry once.  A color remains eligible unless it appears
    in ``used_colors``.  Invalid current-color names are treated as if they
    occur immediately before the first palette entry.

    Args:
        current_color: Palette name from which to begin the forward search.
        used_colors: Collection of palette names that must not be selected.
        palette: Optional palette to search instead of ``COLORS``.  An empty
            palette prevents any selection.

    Returns:
        The next unused palette name, or ``current_color`` when all candidates
        are unavailable and no alternative can be chosen.
    """
    if palette is None:
        palette = list(COLORS.keys())
    if not palette:
        return current_color

    used = set(used_colors)
    start_idx = (
        palette.index(current_color) if current_color in palette else -1
    )
    for step in range(1, len(palette) + 1):
        candidate = palette[(start_idx + step) % len(palette)]
        if candidate not in used:
            return candidate
    return current_color


PATH_COLOR = 226
ENTRY_COLOR = 40
EXIT_COLOR = 196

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
ERASE_LINE = "\033[2K"
CLEAR_DOWN = "\033[J"


@dataclass
class RenderOptions:
    """What the user can change while looking at the maze.

    Attributes:
        show_path: Draw the shortest path.
        wall_color: Name of the colour of the walls (see ``COLORS``).
        pattern_color: Name of the colour of the "42" (see ``COLORS``).
        path_color: Name of the colour of the path (see ``COLORS``).
        use_color: Use ANSI colours. If False, plain characters are used.
    """

    show_path: bool = True
    wall_color: str = "white"
    pattern_color: str = "orange"
    path_color: str = "yellow"
    use_color: bool = True


def supports_color() -> bool:
    """Determine whether ANSI color output is suitable for the terminal.

    Returns:
        ``True`` only when standard output is attached to a terminal, the
        ``NO_COLOR`` convention is absent, and ``TERM`` is not set to "dumb".
        Otherwise, the application should use plain two-character symbols.
    """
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


def _draw_pattern(canvas: list[list[str]], maze: Maze) -> None:
    """Paint the "42" cells, and the walls between them, as PATTERN.

    Without filling the walls in between, each digit would look like a
    set of separated blocks instead of one solid shape.
    """
    cells = maze.pattern_cells
    for x, y in cells:
        canvas[2 * y + 1][2 * x + 1] = PATTERN
        if (x + 1, y) in cells:
            canvas[2 * y + 1][2 * x + 2] = PATTERN
        if (x, y + 1) in cells:
            canvas[2 * y + 2][2 * x + 1] = PATTERN
        if {(x + 1, y), (x, y + 1), (x + 1, y + 1)} <= cells:
            canvas[2 * y + 2][2 * x + 2] = PATTERN


def _draw_path(canvas: list[list[str]], maze: Maze, path: str) -> None:
    """Paint every solution-cell and wall-opening position onto a canvas.

    Args:
        canvas: Cell-kind grid to modify in place.
        maze: Maze whose entry, exit, wall arrangement, and coordinate system
            are used to interpret the path.
        path: Shortest-solution string containing only N, E, S, and W steps.

    Raises:
        GenerationError: If the path contains an invalid step or crosses a
            closed wall.
    """
    cells = path_to_cells(maze, path)
    for (ax, ay), (bx, by) in zip(cells, cells[1:]):
        canvas[2 * ay + 1][2 * ax + 1] = PATH
        canvas[ay + by + 1][ax + bx + 1] = PATH
        canvas[2 * by + 1][2 * bx + 1] = PATH


def _color_code(kind: str, options: RenderOptions) -> int:
    """Resolve a canvas cell kind to its ANSI-256 background color code.

    Args:
        kind: Cell kind such as wall, floor, pattern, path, entry, or exit.
        options: Rendering options that identify the configured wall, pattern,
            and path color names.

    Returns:
        An ANSI-256 color code, or a negative value for kinds that use the
        terminal's default background.
    """
    if kind == WALL:
        return COLORS[options.wall_color]
    if kind == PATTERN:
        return COLORS[options.pattern_color]
    if kind == PATH:
        return COLORS[options.path_color]
    return {
        PATH: PATH_COLOR,
        ENTRY: ENTRY_COLOR,
        EXIT: EXIT_COLOR,
    }.get(kind, -1)


def _paint(kind: str, options: RenderOptions) -> str:
    """Render one canvas position as plain text or an ANSI-colored block.

    Args:
        kind: Logical kind represented by the canvas position.
        options: Rendering configuration controlling plain and colored output.

    Returns:
        Two printable characters.  Colored positions include an ANSI-256
        background sequence and a reset sequence.
    """
    if not options.use_color:
        return PLAIN_SYMBOLS.get(kind, "  ")
    code = _color_code(kind, options)
    if code < 0:
        return "  "
    return f"\033[48;5;{code}m  {RESET}"


def render_canvas(canvas: list[list[str]], options: RenderOptions) -> str:
    """Convert a complete logical canvas into a printable terminal string.

    Args:
        canvas: Two-dimensional grid of logical cell kinds.
        options: Rendering configuration used to convert every kind to text.

    Returns:
        Rows joined by newline characters, with each row rendered from left
        to right into the configured plain or colored representation.
    """
    return "\n".join(
        "".join(_paint(cell, options) for cell in row) for row in canvas
    )


def render_maze(maze: Maze, options: RenderOptions, path: str = "") -> str:
    """Build a logical canvas and return its terminal-ready representation.

    Args:
        maze: Maze model to convert into a drawing.
        options: Rendering configuration, including whether the path is shown.
        path: Optional solution-path string containing N, E, S, and W steps.

    Returns:
        A printable maze string in either plain-symbol or ANSI-color format.
    """
    drawn_path = path if options.show_path else ""
    canvas = build_canvas(maze, drawn_path)
    return render_canvas(canvas, options)


def display_frame(
    maze: Maze,
    options: RenderOptions,
    path: str = "",
    message: str = "",
    menu: str = "",
) -> None:
    """Render and write a complete interactive terminal frame.

    Args:
        maze: Maze model to display.
        options: Rendering and color configuration for this frame.
        path: Optional solution-path string to include in the drawing.
        message: Optional transient status message to place below the maze.
        menu: Optional numbered menu text to place at the bottom of the frame.

    Side Effects:
        Writes the complete rendered frame to standard output and immediately
        flushes the output stream.
    """
    content = render_maze(maze, options, path)
    if options.use_color and sys.stdout.isatty():
        msg_line = f"{ERASE_LINE}{message}" if message else ERASE_LINE
        menu_line = f"{ERASE_LINE}{menu}"
        output = (
            f"{CURSOR_HOME}{content}\n\n"
            f"{msg_line}\n\n"
            f"{menu_line}\n"
            f"{CLEAR_DOWN}"
        )
    else:
        msg_line = f"\n{message}\n" if message else "\n"
        output = f"{content}{msg_line}\n{menu}\n"

    sys.stdout.write(output)
    sys.stdout.flush()


def animate_generation(
    maze: Maze,
    options: RenderOptions,
    delay: float | None = None,
) -> None:
    """Animate maze generation using generator.generate_steps.

    Clears the maze cells first, then carves walls step by step,
    redrawing the canvas in place to produce a smooth animation.

    Args:
        maze: Maze model to be generated.
        options: Rendering options including color and theme.
        delay: Delay in seconds between animation frames.
    """
    maze.cells = [
        [ALL_WALLS for _ in range(maze.width)] for _ in range(maze.height)
    ]
    if not (sys.stdout.isatty() and options.use_color):
        generate(maze)
        return

    total_cells = maze.width * maze.height
    if delay is None:
        delay = max(0.001, min(0.015, 1.2 / max(total_cells * 2, 1)))

    sys.stdout.write(CLEAR_SCREEN)
    sys.stdout.flush()

    redraw_every = 1 if total_cells <= 400 else 2
    step_idx = 0

    try:
        for step in generate_steps(maze):
            step_idx += 1
            if step_idx % redraw_every != 0:
                continue

            canvas = build_canvas(maze)
            cx, cy = step.cell
            if 0 <= cx < maze.width and 0 <= cy < maze.height:
                canvas[2 * cy + 1][2 * cx + 1] = PATH

            content = render_canvas(canvas, options)
            sys.stdout.write(
                f"{CURSOR_HOME}{content}\n\n"
                f"{ERASE_LINE}Generating maze...\n\n"
                f"{ERASE_LINE}\n"
                f"{CLEAR_DOWN}"
            )
            sys.stdout.flush()
            if delay > 0:
                time.sleep(delay)
    except KeyboardInterrupt:
        generate(maze)
