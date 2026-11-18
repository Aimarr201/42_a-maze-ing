"""Interactive menu and keyboard input for the maze TUI.

This module handles everything related to user interaction:
reading keypresses, choosing which menu string to display, and
running the main event loop that ties keyboard input to maze actions.

It is intentionally separate from ``display.py``, which owns all
rendering logic (canvas building, colour painting, frame output).
"""
import select
import sys
import time
from typing import TypedDict

from mazegen.exporter import export_maze
from mazegen.generator import generate
from mazegen.maze import Maze
from mazegen.pattern import apply_pattern_42
from mazegen.solver import solve_maze

from display import (
    CLEAR_SCREEN,
    COLORS,
    RESET,
    RenderOptions,
    animate_generation,
    display_frame,
    get_next_color,
    render_maze,
    supports_color,
)


PATTERN_WARNING = (
    "Pattern '42' cannot be placed in this maze, generating without it."
)


class StatusState(TypedDict):
    """Represent a temporary status message in the interactive menu.

    The text field contains the message currently displayed beneath the maze.
    The deadline field stores the monotonic clock timestamp at which the
    message should be removed.  Both fields are kept together so that all
    menu actions can update status information consistently.

    Attributes:
        text: The status message currently visible to the user.
        deadline: The monotonic time at which ``text`` expires.
    """

    text: str
    deadline: float


def _read_key(timeout: float | None = None) -> str:
    """Read one menu command from standard input with timeout support.

    Interactive terminals use raw mode and ``select`` to capture a single
    character or an escape sequence without waiting for Enter.  Non-interactive
    input is read line by line, which is useful for automated tests and piped
    commands.  If terminal handling fails, the function falls back to
    Python's normal line input.

    Args:
        timeout: Maximum seconds to wait for input.  ``None`` waits until input
            is available.  Zero performs a non-blocking check.

    Returns:
        One character, the first character of an input line, or an escape
        sequence.  An empty string means that the timeout expired, while "7"
        represents the quit action when input reaches end-of-file.
    """
    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        if not line:
            return "7"
        return line.strip()[:1]

    try:
        import termios
        import tty

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)

            if timeout is not None:
                rlist, _, _ = select.select([sys.stdin], [], [], timeout)
                if not rlist:
                    return ""

            ch = sys.stdin.read(1)
            if ch == "\033":
                rlist, _, _ = select.select([sys.stdin], [], [], 0.05)
                if rlist:
                    sequence = ch + sys.stdin.read(2)
                    return sequence
                return ch
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    except Exception:
        try:
            line = input()
            return line.strip()[:1]
        except (EOFError, KeyboardInterrupt):
            return "7"


def pick_menu(
    is_generated: bool,
    animate: bool,
    show_path: bool,
    pattern_color: str | None = None,
    use_color: bool = True,
) -> str:
    """Build the interactive menu line for the maze's current state.

    Args:
        is_generated: Whether a maze has already been generated.
        animate: Whether generation animation is currently enabled.
        show_path: Whether the shortest path should be displayed.
        pattern_color: Optional color name to highlight the '42' menu label.
        use_color: Whether ANSI color formatting should be applied.

    Returns:
        The complete menu text, including numbered actions and current state
        labels for path and animation options.
    """
    action = "Hide path" if show_path else "Show path"
    state = "ON" if animate else "OFF"
    label = "New maze" if is_generated else "Generate"
    if pattern_color and use_color and pattern_color in COLORS:
        code = COLORS[pattern_color]
        label_42 = f"\033[1;38;5;{code}m42{RESET} colour"
    else:
        label_42 = "42 colour"
    return (
        f"[1] {label}  [2] {action}  [3] Wall colour  "
        f"[4] {label_42}  [5] Path colour  [6] Animation {state}  "
        "[7] Quit"
    )


def set_status_message(state: StatusState, message: str) -> None:
    """Set a temporary status message and give it a four-second lifetime.

    Args:
        state: Mutable status dictionary associated with the interactive loop.
        message: Human-readable text to display beneath the maze and menu.
    """
    state["text"] = message
    state["deadline"] = time.monotonic() + 4.0


def update_status_message(state: StatusState) -> str:
    """Remove an expired status message and return the remaining text.

    Args:
        state: Mutable status dictionary containing the text and deadline.

    Returns:
        The current status text, or an empty string once the deadline expires.
    """
    if state["text"] and time.monotonic() >= state["deadline"]:
        state["text"] = ""
        state["deadline"] = 0.0
    return state["text"]


def _do_generate(
    maze: Maze,
    options: RenderOptions,
    animate: bool,
) -> bool:
    """Generate the maze and report whether the 42 pattern was placed."""
    maze.pattern_cells = set()
    pattern_applied = apply_pattern_42(maze)
    if sys.stdout.isatty() and animate:
        animate_generation(maze, options)
    else:
        generate(maze)

    return pattern_applied


def interactive_loop(
    maze: Maze,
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
    opts: RenderOptions = (
        options
        if options is not None
        else RenderOptions(use_color=supports_color())
    )

    if not sys.stdin.isatty():
        if not is_generated:
            maze.pattern_cells = set()
            if not apply_pattern_42(maze):
                print(PATTERN_WARNING, file=sys.stderr)
            generate(maze)
            initial_path = solve_maze(maze)
            export_maze(maze, initial_path)
        content = render_maze(maze, opts, path=initial_path)
        sys.stdout.write(f"{content}\n")
        sys.stdout.flush()
        return

    current_path = initial_path
    animate = True

    if opts.use_color and sys.stdout.isatty():
        sys.stdout.write(CLEAR_SCREEN)
        sys.stdout.flush()

    status: StatusState = {"text": "", "deadline": 0.0}
    pattern_applied: bool = True
    easter_egg_active: bool = False
    while True:
        message = update_status_message(status)
        menu_pattern_color = (
            opts.pattern_color if easter_egg_active else None
        )
        menu = pick_menu(
            is_generated,
            animate,
            opts.show_path,
            pattern_color=menu_pattern_color,
            use_color=opts.use_color,
        )

        display_frame(
            maze, opts, path=current_path, message=message, menu=menu
        )

        timeout = None
        if status["text"]:
            remaining = status["deadline"] - time.monotonic()
            timeout = max(0.0, remaining)

        try:
            key = _read_key(timeout)
        except KeyboardInterrupt:
            break

        if key == "":
            continue
        if key.startswith("\x1b"):
            continue

        if key == "1":
            if is_generated:
                maze.seed = None

            pattern_applied = _do_generate(maze, opts, animate)
            easter_egg_active = False
            current_path = solve_maze(maze)
            export_maze(maze, current_path)
            is_generated = True
            if pattern_applied:
                set_status_message(status, "Maze generated!")
            else:
                set_status_message(
                    status,
                    f"Maze generated! {PATTERN_WARNING}",
                )

        elif key == "2":
            if not is_generated:
                set_status_message(
                    status, "Please generate the maze first [1]!"
                )
            else:
                opts.show_path = not opts.show_path
                status_text = "ON" if opts.show_path else "OFF"
                set_status_message(status, f"Path: {status_text}")

        elif key == "3":
            opts.wall_color = get_next_color(
                opts.wall_color,
                {opts.pattern_color, opts.path_color},
            )
            set_status_message(status, f"Wall color: {opts.wall_color}")

        elif key == "4":
            opts.pattern_color = get_next_color(
                opts.pattern_color,
                {opts.wall_color, opts.path_color},
            )
            if is_generated and not pattern_applied:
                easter_egg_active = True
            set_status_message(status, f"42 color: {opts.pattern_color}")

        elif key == "5":
            opts.path_color = get_next_color(
                opts.path_color,
                {opts.wall_color, opts.pattern_color},
            )
            set_status_message(status, f"Path color: {opts.path_color}")

        elif key == "6":
            animate = not animate
            status_text = "ON" if animate else "OFF"
            set_status_message(status, f"Animation: {status_text}")

        elif key in ("7", "\x03", "\x04", "\033"):
            break
