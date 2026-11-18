"""Test suite for maze generation algorithms and layout validation.

The cases verify both supported generation algorithms, perfect and non-perfect
layouts, the "42" pattern, structural validation rules, invalid layouts,
generation retries, and cycle and connectivity constraints.  Fixtures are
constructed explicitly so generated geometry can be checked
deterministically.
"""

import pytest

from mazegen.errors import DataValidationError, GenerationError
from mazegen.generator import generate
from mazegen.maze import ALL_WALLS, Maze
from mazegen.pattern import pattern_42_cells


def make_generated_maze(
    perfect: bool = True,
    pattern_cells: set[tuple[int, int]] | None = None,
) -> Maze:
    """Create and generate a maze fixture for layout tests.

    Args:
        perfect: Whether to generate a perfect maze.
        pattern_cells: Optional blocked cells forming a pattern.

    Returns:
        A generated Maze instance.
    """
    maze = Maze.model_construct(
        width=10,
        height=10,
        entry=(0, 0),
        exit=(9, 9),
        cells=[[ALL_WALLS] * 10 for _ in range(10)],
        pattern_cells=pattern_cells or set(),
        seed=42,
        perfect=perfect,
        output_file="maze.txt",
    )
    generate(maze, loop_ratio=0.2)
    return maze


def test_generated_perfect_maze_has_a_valid_layout() -> None:
    """Test valid layout constraints for a perfect maze."""
    assert make_generated_maze().has_valid_layout()


@pytest.mark.parametrize("algorithm", ["backtracker", "prim"])
def test_supported_algorithms_generate_valid_perfect_mazes(
    algorithm: str,
) -> None:
    """Test valid layout generation with each supported algorithm."""
    maze = Maze(
        width=10,
        height=10,
        entry=(0, 0),
        exit=(9, 9),
        output_file="maze.txt",
        perfect=True,
        seed=42,
        algorithm=algorithm,
    )
    generate(maze)

    assert maze.has_valid_layout()


def test_unknown_algorithm_is_rejected() -> None:
    """Test rejection of an unknown maze generation algorithm."""
    with pytest.raises(DataValidationError, match="Algorithm must be"):
        Maze(
            width=10,
            height=10,
            entry=(0, 0),
            exit=(9, 9),
            output_file="maze.txt",
            algorithm="unknown",
        )


def test_generated_nonperfect_maze_has_a_valid_layout() -> None:
    """Test valid layout constraints for a non-perfect maze."""
    assert make_generated_maze(perfect=False).has_valid_layout()


def test_generated_maze_with_pattern_has_a_valid_layout() -> None:
    """Test valid layout generation with a pattern."""
    pattern_cells = pattern_42_cells(Maze.model_construct(width=10, height=10))
    assert pattern_cells is not None

    maze = make_generated_maze(pattern_cells=pattern_cells)

    assert maze.has_valid_layout()


def test_generated_nonperfect_maze_with_pattern_has_a_valid_layout() -> None:
    """Test valid non-perfect layout generation with a pattern."""
    pattern_cells = pattern_42_cells(Maze.model_construct(width=10, height=10))
    assert pattern_cells is not None

    maze = make_generated_maze(perfect=False, pattern_cells=pattern_cells)

    assert maze.has_valid_layout()


@pytest.mark.parametrize(
    "change",
    [
        "remove_last_row",
        "set_invalid_wall_mask",
        "remove_north_wall",
        "toggle_east_wall",
    ],
)
def test_layout_rejects_invalid_structure(change: str) -> None:
    """Test rejection of invalid dimensions and mutually inconsistent walls.

    Args:
        change: Name identifying the structural mutation applied to a valid
            generated maze.
    """
    maze = make_generated_maze()

    if change == "remove_last_row":
        maze.cells = maze.cells[:-1]
    elif change == "set_invalid_wall_mask":
        maze.cells[0][0] = 16
    elif change == "remove_north_wall":
        maze.cells[0][0] &= ~1
    else:
        maze.cells[0][0] ^= 2

    assert not maze.has_valid_layout()


def test_perfect_layout_rejects_an_extra_cycle() -> None:
    """Test rejection of extra cycles in perfect mazes."""
    maze = make_generated_maze()
    closed_edge = next(
        (coord, direction)
        for y in range(maze.height)
        for x in range(maze.width)
        for coord, direction in [((x, y), "E"), ((x, y), "S")]
        if maze.in_bounds(maze.neighbor(coord, direction))
        and maze.has_wall(coord, direction)
    )

    maze.remove_wall(*closed_edge)

    assert not maze.has_valid_layout()


def test_layout_rejects_a_disconnected_cell() -> None:
    """Test rejection of layouts with a disconnected cell."""
    maze = make_generated_maze()
    leaf = next(
        (x, y)
        for y in range(maze.height)
        for x in range(maze.width)
        if len(maze.open_neighbors((x, y))) == 1
    )
    direction, _ = maze.open_neighbors(leaf)[0]
    maze.add_wall(leaf, direction)

    assert not maze.has_valid_layout()


def test_layout_rejects_a_pattern_cell_that_is_not_closed() -> None:
    """Test rejection of pattern cells that are not fully closed."""
    pattern_cells = pattern_42_cells(Maze.model_construct(width=10, height=10))
    assert pattern_cells is not None
    maze = make_generated_maze(pattern_cells=pattern_cells)
    pattern_cell = next(iter(pattern_cells))
    maze.cells[pattern_cell[1]][pattern_cell[0]] &= ~ALL_WALLS

    assert not maze.has_valid_layout()


def test_layout_rejects_equal_entry_and_exit() -> None:
    """Test rejection of layouts with identical entry and exit points."""
    maze = make_generated_maze()
    maze.exit = maze.entry

    assert not maze.has_valid_layout()


def test_generate_raises_generation_error_on_invalid_layout() -> None:
    """Test generation failure after repeated invalid layouts."""
    maze = Maze.model_construct(
        width=10,
        height=10,
        entry=(0, 0),
        exit=(0, 0),
        cells=[[ALL_WALLS] * 10 for _ in range(10)],
        pattern_cells=set(),
        seed=42,
        perfect=True,
        output_file="maze.txt",
    )
    with pytest.raises(GenerationError, match="valid maze layout"):
        generate(maze, max_attempts=5)


def test_generate_retries_until_valid_layout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Test that generation retries after an invalid layout."""
    maze = Maze.model_construct(
        width=10,
        height=10,
        entry=(0, 0),
        exit=(9, 9),
        cells=[[ALL_WALLS] * 10 for _ in range(10)],
        pattern_cells=set(),
        seed=42,
        perfect=True,
        output_file="maze.txt",
    )
    real_validator = Maze.has_valid_layout
    call_count = 0

    def mock_validator(self: Maze) -> bool:
        """Return invalid layouts twice before using the real validator."""
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            return False
        return real_validator(self)

    monkeypatch.setattr(Maze, "has_valid_layout", mock_validator)
    generate(maze)

    assert call_count == 3
    assert maze.has_valid_layout()
