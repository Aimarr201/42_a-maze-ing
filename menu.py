"""Interactive menu and keyboard input for the maze TUI.

This module handles everything related to user interaction:
reading keypresses, choosing which menu string to display, and
running the main event loop that ties keyboard input to maze actions.

It is intentionally separate from ``display.py``, which owns all
rendering logic (canvas building, colour painting, frame output).
"""
import sys

from mazegen.exporter import export_maze
from mazegen.generator import generate
from mazegen.maze import ALL_WALLS
from mazegen.solver import solve_maze

from display import (
    CLEAR_SCREEN,
    PATTERN_COLORS,
    RESET,
    WALL_COLORS,
    RenderOptions,
    animate_generation,
    display_frame,
    render_maze,
    supports_color,
)

MENU_START = (
    "[1] Generate  [2] Show/hide path  [3] Wall colour  "
    "[4] 42 colour  [a] Anim ON  [5] Quit"
)
MENU = (
    "[1] New maze  [2] Show/hide path  [3] Wall colour  "
    "[4] 42 colour  [a] Anim ON  [5] Quit"
)
MENU_ANIM_OFF = (
    "[1] New maze  [2] Show/hide path  [3] Wall colour  "
    "[4] 42 colour  [a] Anim OFF  [5] Quit"
)
MENU_START_ANIM_OFF = (
    "[1] Generate  [2] Show/hide path  [3] Wall colour  "
    "[4] 42 colour  [a] Anim OFF  [5] Quit"
)


def _read_key() -> str:
    """Read a single keypress from standard input."""
    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        if not line:
            return "5"
        return line.strip()[:1]

    try:
        import termios
        import tty

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == "\033":
                import select
                rlist, _, _ = select.select([sys.stdin], [], [], 0.05)
                if rlist:
                    sequence = ch + sys.stdin.read(2)
                    return sequence
                return ""
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    except Exception:
        try:
            line = input()
            return line.strip()[:1]
        except (EOFError, KeyboardInterrupt):
            return "5"


def pick_menu(is_generated: bool, animate: bool) -> str:
    """Return the right menu string based on current state.

    Args:
        is_generated: Whether the maze has already been generated.
        animate:      Whether animation is currently enabled.
    """
    if is_generated:
        return MENU if animate else MENU_ANIM_OFF
    return MENU_START if animate else MENU_START_ANIM_OFF


def interactive_loop(
    maze,
    options: RenderOptions | None = None,
    initial_path: str = "",
    is_generated: bool = False,
) -> None:
    """Run the interactive UI loop for the maze.

    Allows the user to generate/regenerate, toggle the shortest path,
    rotate wall/pattern colors, and quit.

    Args:
        maze: Maze instance to interact with.
        options: Rendering options. If None, default options are used.
        initial_path: Precomputed path string.
        is_generated: Whether the maze has already been generated.
    """
    if options is None:
        options = RenderOptions(
            show_path=False,
            wall_color="white",
            pattern_color="orange",
            use_color=supports_color(),
        )

    if not sys.stdin.isatty():
        if not is_generated:
            generate(maze)
            initial_path = solve_maze(maze)
            export_maze(maze, initial_path)
        content = render_maze(maze, options, path=initial_path)
        sys.stdout.write(f"{content}\n")
        sys.stdout.flush()
        return

    wall_color_idx = (
        WALL_COLORS.index(options.wall_color)
        if options.wall_color in WALL_COLORS
        else 0
    )
    pattern_color_idx = (
        PATTERN_COLORS.index(options.pattern_color)
        if options.pattern_color in PATTERN_COLORS
        else 0
    )

    current_path = initial_path
    animate = True

    menu = pick_menu(is_generated, animate)

    if options.use_color and sys.stdout.isatty():
        sys.stdout.write(CLEAR_SCREEN)
        sys.stdout.flush()

    message = ""
    while True:
        display_frame(
            maze, options, path=current_path, message=message, menu=menu
        )
        message = ""

        try:
            key = _read_key()
        except KeyboardInterrupt:
            break

        if key == "":
            continue
        if key.startswith("\x1b"):
            continue

        if key in ("1", "n", "N", "g", "G"):
            if is_generated:
                maze.seed = None

            if sys.stdout.isatty() and animate:
                animate_generation(maze, options)
            else:
                maze.cells = [
                    [ALL_WALLS for _ in range(maze.width)]
                    for _ in range(maze.height)
                ]
                generate(maze)

            current_path = solve_maze(maze)
            export_maze(maze, current_path)
            is_generated = True
            menu = pick_menu(is_generated, animate)
            message = "Maze generated!"
        elif key in ("2", "p", "P"):
            if not is_generated:
                message = "Please generate the maze first [1]!"
            else:
                options.show_path = not options.show_path
                status = "ON" if options.show_path else "OFF"
                message = f"Path: {status}"
        elif key in ("3", "w", "W", "c", "C"):
            wall_color_idx = (wall_color_idx + 1) % len(WALL_COLORS)
            options.wall_color = WALL_COLORS[wall_color_idx]
            message = f"Wall color: {options.wall_color}"
        elif key == "4":
            pattern_color_idx = (
                (pattern_color_idx + 1) % len(PATTERN_COLORS)
            )
            options.pattern_color = PATTERN_COLORS[pattern_color_idx]
            message = f"42 color: {options.pattern_color}"
        elif key in ("a", "A"):
            animate = not animate
            status = "ON" if animate else "OFF"
            menu = pick_menu(is_generated, animate)
            message = f"Animation: {status}"
        elif key in ("5", "q", "Q", "\x03", "\x04", "\033"):
            break

    if options.use_color and sys.stdout.isatty():
        sys.stdout.write(f"{RESET}\n")
        sys.stdout.flush()
