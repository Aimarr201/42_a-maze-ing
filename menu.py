"""Interactive menu and keyboard input for the maze TUI.

This module handles everything related to user interaction:
reading keypresses, choosing which menu string to display, and
running the main event loop that ties keyboard input to maze actions.

It is intentionally separate from ``display.py``, which owns all
rendering logic (canvas building, colour painting, frame output).
"""
import sys
import time

from mazegen.exporter import export_maze
from mazegen.generator import generate
from mazegen.maze import ALL_WALLS
from mazegen.solver import solve_maze

from display import (
    CLEAR_SCREEN,
    PATTERN_COLORS,
    PATH_COLORS,
    RESET,
    WALL_COLORS,
    RenderOptions,
    animate_generation,
    display_frame,
    render_maze,
    supports_color,
)


def _read_key() -> str:
    """Read a single keypress from standard input.

    When a timeout is provided, the function returns an empty string if no key is
    pressed before it expires. This lets the UI automatically clear transient
    status messages after a few seconds.
    """
    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        if not line:
            return "6"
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
            return "6"


def pick_menu(is_generated: bool, animate: bool, show_path: bool) -> str:
    """Return the right menu string based on current state."""
    action = "Hide path" if show_path else "Show path"
    state = "ON" if animate else "OFF"
    label = "New maze" if is_generated else "Generate"
    return (
        f"[1] {label}  [2] {action}  [3] Wall colour  "
        f"[4] 42 colour  [5] Path colour  [a] Animation {state}  [6] Quit"
    )


def set_status_message(state: dict[str, str | float], message: str) -> None:
    """Set a transient status message that lasts 4 seconds."""
    state["text"] = message
    state["deadline"] = time.monotonic() + 4.0


def update_status_message(state: dict[str, str | float]) -> str:
    """Clear the message once its timeout has expired and return its text."""
    if state["text"] and time.monotonic() >= state["deadline"]:
        state["text"] = ""
        state["deadline"] = 0.0
    return str(state["text"])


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
            path_color="yellow",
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
    path_color_idx = (
        PATH_COLORS.index(options.path_color)
        if options.path_color in PATH_COLORS
        else 0
    )

    current_path = initial_path
    animate = True
    menu = pick_menu(is_generated, animate, options.show_path)

    if options.use_color and sys.stdout.isatty():
        sys.stdout.write(CLEAR_SCREEN)
        sys.stdout.flush()

    status = {"text": "", "deadline": 0.0}
    message = ""
    while True:
        message = update_status_message(status)

        display_frame(
            maze, options, path=current_path, message=message, menu=menu
        )

        try:
            key = _read_key()
        except KeyboardInterrupt:
            break

        if key == "":
            message = update_status_message(status)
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
            menu = pick_menu(is_generated, animate, options.show_path)
            set_status_message(status, "Maze generated!")
            message = status["text"]
        elif key in ("2", "p", "P"):
            if not is_generated:
                set_status_message(status, "Please generate the maze first [1]!")
                message = status["text"]
            else:
                options.show_path = not options.show_path
                menu = pick_menu(is_generated, animate, options.show_path)
                status_text = "ON" if options.show_path else "OFF"
                set_status_message(status, f"Path: {status_text}")
                message = status["text"]
        elif key in ("3", "w", "W", "c", "C"):
            wall_color_idx = (wall_color_idx + 1) % len(WALL_COLORS)
            options.wall_color = WALL_COLORS[wall_color_idx]
            set_status_message(status, f"Wall color: {options.wall_color}")
            message = status["text"]
        elif key == "4":
            pattern_color_idx = (
                (pattern_color_idx + 1) % len(PATTERN_COLORS)
            )
            options.pattern_color = PATTERN_COLORS[pattern_color_idx]
            set_status_message(status, f"42 color: {options.pattern_color}")
            message = status["text"]
        elif key in ("5", "t", "T"):
            path_color_idx = (path_color_idx + 1) % len(PATH_COLORS)
            options.path_color = PATH_COLORS[path_color_idx]
            set_status_message(status, f"Path color: {options.path_color}")
            message = status["text"]
        elif key in ("a", "A"):
            animate = not animate
            status_text = "ON" if animate else "OFF"
            menu = pick_menu(is_generated, animate, options.show_path)
            set_status_message(status, f"Animation: {status_text}")
            message = status["text"]
        elif key in ("6", "q", "Q", "\x03", "\x04", "\033"):
            break
