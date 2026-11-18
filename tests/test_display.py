"""Test suite for terminal rendering and interactive display behavior.

The tests in this module verify canvas dimensions and markers, plain and ANSI
rendering, path and pattern painting, color cycling, frame output, animation,
and non-interactive behavior.  Temporary output files are cleaned up after
each test to prevent test artifacts from persisting in the repository.
"""
from collections.abc import Iterator
import io
from pathlib import Path
import sys
from unittest.mock import patch

import pytest

from display import (
    COLORS,
    ENTRY,
    EXIT,
    FLOOR,
    PATH,
    PATTERN,
    PLAIN_SYMBOLS,
    WALL,
    RenderOptions,
    animate_generation,
    build_canvas,
    display_frame,
    get_next_color,
    render_canvas,
    render_maze,
    supports_color,
)
from mazegen.generator import generate
from mazegen.maze import Maze
from mazegen.solver import solve_maze
from menu import interactive_loop, pick_menu


def make_test_maze(
    width: int = 10,
    height: int = 10,
    entry: tuple[int, int] = (1, 1),
    exit: tuple[int, int] | None = None,
    perfect: bool = True,
) -> Maze:
    """Helper to create and generate a maze for testing."""
    if exit is None:
        exit = (width - 1, height - 1)
    maze = Maze(
        width=width,
        height=height,
        entry=entry,
        exit=exit,
        output_file="test_display_maze.txt",
        perfect=perfect,
    )
    generate(maze)
    return maze


def test_build_canvas_dimensions() -> None:
    """Canvas size must be (2 * height + 1) rows and (2 * width + 1) cols."""
    maze = make_test_maze(width=8, height=6)
    canvas = build_canvas(maze)

    assert len(canvas) == 2 * maze.height + 1
    assert len(canvas[0]) == 2 * maze.width + 1


def test_build_canvas_entry_and_exit() -> None:
    """Canvas must place ENTRY and EXIT markers at correct coordinates."""
    maze = make_test_maze(width=10, height=10, entry=(2, 3), exit=(7, 8))
    canvas = build_canvas(maze)

    assert canvas[2 * 3 + 1][2 * 2 + 1] == ENTRY
    assert canvas[2 * 8 + 1][2 * 7 + 1] == EXIT


def test_build_canvas_draws_path() -> None:
    """Path letters should paint PATH cells on the canvas."""
    maze = make_test_maze(width=8, height=8, entry=(0, 0), exit=(1, 0))
    maze.remove_wall((0, 0), "E")
    canvas = build_canvas(maze, path="E")

    assert canvas[1][2] == PATH


def test_build_canvas_draws_pattern_cells() -> None:
    """Pattern cells in maze should be marked as PATTERN."""
    maze = make_test_maze(width=15, height=15)
    maze.pattern_cells = {(3, 3), (4, 3)}
    canvas = build_canvas(maze)

    assert canvas[2 * 3 + 1][2 * 3 + 1] == PATTERN
    assert canvas[2 * 3 + 1][2 * 4 + 1] == PATTERN
    assert canvas[2 * 3 + 1][2 * 3 + 2] == PATTERN


def test_render_canvas_plain_symbols() -> None:
    """When use_color=False, PLAIN_SYMBOLS should be rendered."""
    canvas = [[WALL, FLOOR], [ENTRY, EXIT]]
    options = RenderOptions(use_color=False)
    rendered = render_canvas(canvas, options)

    expected = (
        f"{PLAIN_SYMBOLS[WALL]}{PLAIN_SYMBOLS[FLOOR]}\n"
        f"{PLAIN_SYMBOLS[ENTRY]}{PLAIN_SYMBOLS[EXIT]}"
    )
    assert rendered == expected


def test_render_canvas_with_ansi_colors() -> None:
    """When use_color=True, ANSI escape sequences should be rendered."""
    canvas = [[WALL]]
    options = RenderOptions(use_color=True, wall_color="blue")
    rendered = render_canvas(canvas, options)

    assert "\033[48;5;27m" in rendered


def test_render_maze_respects_show_path_option() -> None:
    """render_maze should omit path if options.show_path is False."""
    maze = make_test_maze(width=6, height=6)
    path = solve_maze(maze)

    options_no_path = RenderOptions(show_path=False, use_color=False)
    rendered_no_path = render_maze(maze, options_no_path, path)
    assert PLAIN_SYMBOLS[PATH] not in rendered_no_path

    options_with_path = RenderOptions(show_path=True, use_color=False)
    rendered_with_path = render_maze(maze, options_with_path, path)
    assert PLAIN_SYMBOLS[PATH] in rendered_with_path


def test_supports_color_environment() -> None:
    """supports_color respects NO_COLOR and TERM environment variables."""
    with patch.object(sys.stdout, "isatty", return_value=True):
        with patch.dict("os.environ", {"NO_COLOR": "1"}):
            assert supports_color() is False

        with patch.dict("os.environ", {"TERM": "dumb"}, clear=True):
            assert supports_color() is False


def test_animate_generation_completes_maze() -> None:
    """animate_generation completes with a valid solved maze."""
    maze = Maze(
        width=8,
        height=8,
        entry=(0, 0),
        exit=(7, 7),
        output_file="test_anim.txt",
        perfect=True,
    )
    options = RenderOptions(use_color=False)
    with patch.object(sys.stdout, "isatty", return_value=False):
        animate_generation(maze, options)

    solution = solve_maze(maze)
    assert len(solution) > 0


def test_display_frame_outputs_maze_and_menu() -> None:
    """display_frame writes maze content and menu to stdout."""
    maze = make_test_maze(width=5, height=5)
    options = RenderOptions(use_color=False)
    captured = io.StringIO()

    with patch("sys.stdout", captured):
        display_frame(maze, options, message="Test message")

    output = captured.getvalue()
    assert "Test message" in output
    assert PLAIN_SYMBOLS[ENTRY] in output


def test_interactive_loop_non_interactive_prints_and_returns() -> None:
    """In non-interactive mode (not a tty), print once and return."""
    maze = make_test_maze(width=6, height=6)
    options = RenderOptions(use_color=False)
    captured = io.StringIO()

    with patch.object(sys.stdin, "isatty", return_value=False):
        with patch("sys.stdout", captured):
            interactive_loop(maze, options=options)

    output = captured.getvalue()
    assert PLAIN_SYMBOLS[ENTRY] in output
    assert PLAIN_SYMBOLS[EXIT] in output


def test_interactive_loop_menu_interactions(tmp_path: Path) -> None:
    """Interactive loop responds to keys '2' (path), '3' (wall), '5' (quit)."""
    maze = make_test_maze(width=6, height=6)
    maze.output_file = str(tmp_path / "interactive_test.txt")
    options = RenderOptions(
        show_path=False,
        wall_color="white",
        pattern_color="orange",
        use_color=False,
    )

    inputs = ["1", "2", "3", "4", "7"]

    with patch("menu._read_key", side_effect=inputs):
        with patch.object(sys.stdin, "isatty", return_value=True):
            with patch.object(sys.stdout, "isatty", return_value=True):
                with patch("sys.stdout.write"):
                    interactive_loop(maze, options=options)

    assert options.show_path is True
    assert options.wall_color == "grey"
    assert options.pattern_color == "pink"


def test_get_next_color_advances_and_skips_used() -> None:
    """get_next_color advances to next palette color and skips used ones."""
    assert len(COLORS) > 0
    next_col = get_next_color("white", used_colors={"grey"})
    assert next_col == "blue"

    next_col = get_next_color("pink", used_colors=set())
    assert next_col == "yellow"

    next_col = get_next_color("pink", used_colors={"yellow", "white"})
    assert next_col == "grey"


def test_interactive_loop_color_cycling_no_conflict(tmp_path: Path) -> None:
    """Changing colors cycles through COLORS without sharing colors."""
    maze = make_test_maze(width=6, height=6)
    maze.output_file = str(tmp_path / "color_conflict_test.txt")
    options = RenderOptions(
        wall_color="yellow",
        pattern_color="white",
        path_color="grey",
        use_color=False,
    )

    inputs = ["3", "7"]
    with patch("menu._read_key", side_effect=inputs):
        with patch.object(sys.stdin, "isatty", return_value=True):
            with patch.object(sys.stdout, "isatty", return_value=True):
                with patch("sys.stdout.write"):
                    interactive_loop(maze, options=options)

    assert options.wall_color == "blue"
    used = {options.wall_color, options.pattern_color, options.path_color}
    assert len(used) == 3


def test_interactive_loop_shows_generate_initially(
    tmp_path: Path,
) -> None:
    """Menu shows '[1] Generate' on launch and '[1] New maze' later."""
    maze = Maze(
        width=6,
        height=6,
        entry=(0, 0),
        exit=(5, 5),
        output_file=str(tmp_path / "gen_test.txt"),
        perfect=True,
    )
    options = RenderOptions(use_color=False)
    captured: list[str] = []

    def mock_display_frame(
        m: Maze,
        opt: RenderOptions,
        path: str = "",
        message: str = "",
        menu: str = "",
    ) -> None:
        """Capture menu text passed to display_frame."""
        captured.append(menu)

    with patch("menu.display_frame", side_effect=mock_display_frame):
        with patch("menu._read_key", side_effect=["1", "7"]):
            with patch.object(sys.stdin, "isatty", return_value=True):
                with patch.object(sys.stdout, "isatty", return_value=False):
                    interactive_loop(maze, options=options)

    assert "[1] Generate" in captured[0]
    assert "[1] New maze" in captured[1]


def test_interactive_loop_status_message_when_pattern_omitted(
    tmp_path: Path,
) -> None:
    """Indicate maze generated and pattern omitted when pattern cannot fit."""
    maze = Maze(
        width=6,
        height=6,
        entry=(0, 0),
        exit=(5, 5),
        output_file=str(tmp_path / "small_maze.txt"),
        perfect=True,
    )
    options = RenderOptions(use_color=False)
    captured_messages: list[str] = []

    def mock_display_frame(
        m: Maze,
        opt: RenderOptions,
        path: str = "",
        message: str = "",
        menu: str = "",
    ) -> None:
        """Capture status messages passed to display_frame."""
        captured_messages.append(message)

    with patch("menu.display_frame", side_effect=mock_display_frame):
        with patch("menu._read_key", side_effect=["1", "7"]):
            with patch.object(sys.stdin, "isatty", return_value=True):
                with patch.object(sys.stdout, "isatty", return_value=False):
                    interactive_loop(maze, options=options)

    assert len(captured_messages) >= 2
    assert "Maze generated!" in captured_messages[1]
    assert "Pattern '42' cannot be placed" in captured_messages[1]


def test_interactive_loop_status_message_when_pattern_placed(
    tmp_path: Path,
) -> None:
    """When pattern fits, status message simply says 'Maze generated!'."""
    maze = Maze(
        width=15,
        height=15,
        entry=(0, 0),
        exit=(14, 14),
        output_file=str(tmp_path / "large_maze.txt"),
        perfect=True,
    )
    options = RenderOptions(use_color=False)
    captured_messages: list[str] = []

    def mock_display_frame(
        m: Maze,
        opt: RenderOptions,
        path: str = "",
        message: str = "",
        menu: str = "",
    ) -> None:
        """Capture status messages passed to display_frame."""
        captured_messages.append(message)

    with patch("menu.display_frame", side_effect=mock_display_frame):
        with patch("menu._read_key", side_effect=["1", "7"]):
            with patch.object(sys.stdin, "isatty", return_value=True):
                with patch.object(sys.stdout, "isatty", return_value=False):
                    interactive_loop(maze, options=options)

    assert len(captured_messages) >= 2
    assert captured_messages[1] == "Maze generated!"


def test_pick_menu_formats_42_color() -> None:
    """Verify pick_menu highlights 42 with ANSI color when requested."""
    menu_colored = pick_menu(
        is_generated=True,
        animate=False,
        show_path=False,
        pattern_color="orange",
        use_color=True,
    )
    assert "\033[1;38;5;208m42\033[0m colour" in menu_colored

    menu_plain = pick_menu(
        is_generated=True,
        animate=False,
        show_path=False,
        pattern_color="orange",
        use_color=False,
    )
    assert "[4] 42 colour" in menu_plain

    menu_no_highlight = pick_menu(
        is_generated=True,
        animate=False,
        show_path=False,
        pattern_color=None,
        use_color=True,
    )
    assert "[4] 42 colour" in menu_no_highlight


def test_interactive_loop_easter_egg_colors_menu_42(
    tmp_path: Path,
) -> None:
    """Menu 42 text is colored when pattern omitted and key 4 pressed."""
    maze = Maze(
        width=6,
        height=6,
        entry=(0, 0),
        exit=(5, 5),
        output_file=str(tmp_path / "easter_egg.txt"),
        perfect=True,
    )
    options = RenderOptions(use_color=True, pattern_color="orange")
    captured_menus: list[str] = []

    def mock_display_frame(
        m: Maze,
        opt: RenderOptions,
        path: str = "",
        message: str = "",
        menu: str = "",
    ) -> None:
        """Capture menu text passed to display_frame."""
        captured_menus.append(menu)

    with patch("menu.display_frame", side_effect=mock_display_frame):
        with patch("menu._read_key", side_effect=["1", "4", "7"]):
            with patch.object(sys.stdin, "isatty", return_value=True):
                with patch.object(sys.stdout, "isatty", return_value=False):
                    interactive_loop(maze, options=options)

    assert "[4] 42 colour" in captured_menus[0]
    assert "[4] 42 colour" in captured_menus[1]
    assert "\033[1;38;5;" in captured_menus[2]


@pytest.fixture
def cleanup_output_file() -> Iterator[None]:
    """Remove the output file created by display tests after execution."""
    yield
    for path in Path(".").glob("test_display_maze.txt"):
        path.unlink(missing_ok=True)
    for path in Path(".").glob("test_anim.txt"):
        path.unlink(missing_ok=True)
    for path in Path(".").glob("solver-test.txt"):
        path.unlink(missing_ok=True)
    for path in Path(".").glob("interactive_test.txt"):
        path.unlink(missing_ok=True)
    for path in Path(".").glob("gen_test.txt"):
        path.unlink(missing_ok=True)


@pytest.fixture(autouse=True)
def cleanup_display_outputs(cleanup_output_file: None) -> Iterator[None]:
    """Ensure display-related output files are deleted after each test."""
    yield
