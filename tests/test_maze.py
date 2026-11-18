from collections.abc import Callable

import pytest

from mazegen.errors import DataValidationError, GenerationError
from mazegen.generator import generate
from mazegen.maze import ALL_WALLS, Maze
from mazegen.pattern import pattern_42_cells


def make_generated_maze(
    perfect: bool = True,
    pattern_cells: set[tuple[int, int]] | None = None,
) -> Maze:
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
    assert make_generated_maze().has_valid_layout()


@pytest.mark.parametrize("algorithm", ["backtracker", "prim"])
def test_supported_algorithms_generate_valid_perfect_mazes(
    algorithm: str,
) -> None:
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
    assert make_generated_maze(perfect=False).has_valid_layout()


def test_generated_maze_with_pattern_has_a_valid_layout() -> None:
    pattern_cells = pattern_42_cells(Maze.model_construct(width=10, height=10))
    assert pattern_cells is not None

    maze = make_generated_maze(pattern_cells=pattern_cells)

    assert maze.has_valid_layout()


def test_generated_nonperfect_maze_with_pattern_has_a_valid_layout() -> None:
    pattern_cells = pattern_42_cells(Maze.model_construct(width=10, height=10))
    assert pattern_cells is not None

    maze = make_generated_maze(perfect=False, pattern_cells=pattern_cells)

    assert maze.has_valid_layout()


@pytest.mark.parametrize(
    "change",
    [
        lambda maze: setattr(maze, "cells", maze.cells[:-1]),
        lambda maze: maze.cells[0].__setitem__(0, 16),
        lambda maze: maze.cells[0].__setitem__(0, maze.cells[0][0] & ~1),
        lambda maze: maze.cells[0].__setitem__(0, maze.cells[0][0] ^ 2),
    ],
)
def test_layout_rejects_invalid_structure(
    change: Callable[[Maze], None],
) -> None:
    maze = make_generated_maze()
    change(maze)

    assert not maze.has_valid_layout()


def test_perfect_layout_rejects_an_extra_cycle() -> None:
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
    pattern_cells = pattern_42_cells(Maze.model_construct(width=10, height=10))
    assert pattern_cells is not None
    maze = make_generated_maze(pattern_cells=pattern_cells)
    pattern_cell = next(iter(pattern_cells))
    maze.cells[pattern_cell[1]][pattern_cell[0]] &= ~ALL_WALLS

    assert not maze.has_valid_layout()


def test_layout_rejects_equal_entry_and_exit() -> None:
    maze = make_generated_maze()
    maze.exit = maze.entry

    assert not maze.has_valid_layout()


def test_generate_raises_generation_error_on_invalid_layout() -> None:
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
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            return False
        return real_validator(self)

    monkeypatch.setattr(Maze, "has_valid_layout", mock_validator)
    generate(maze)

    assert call_count == 3
    assert maze.has_valid_layout()
