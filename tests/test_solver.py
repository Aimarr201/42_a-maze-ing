"""Test suite for solution-path conversion and breadth-first solving.

The cases verify valid and invalid direction letters, wall crossings, cycles,
empty paths, reachable and unreachable endpoints, shortest-path selection,
and preservation of the maze wall grid during solving.
"""

import pytest

from mazegen.errors import GenerationError
from mazegen.maze import Coord, Maze
from mazegen.solver import path_to_cells, solve_maze


def make_maze(entry: Coord = (0, 0), exit: Coord = (4, 4)) -> Maze:
    """Create a 5-by-5 maze fixture with configurable endpoints."""
    return Maze(
        width=5,
        height=5,
        entry=entry,
        exit=exit,
        perfect=True,
        output_file="solver-test.txt",
    )


def open_path(maze: Maze, path: str) -> None:
    """Open a sequence of walls following a direction string."""
    current = maze.entry
    for direction in path:
        maze.remove_wall(current, direction)
        current = maze.neighbor(current, direction)


@pytest.mark.parametrize(
    ("direction", "expected"),
    [
        ("N", [(2, 2), (2, 1)]),
        ("E", [(2, 2), (3, 2)]),
        ("S", [(2, 2), (2, 3)]),
        ("W", [(2, 2), (1, 2)]),
    ],
)
def test_path_to_cells_accepts_all_directions(
    direction: str, expected: list[Coord]
) -> None:
    """Test conversion of each supported direction."""
    maze = make_maze(entry=(2, 2), exit=expected[-1])
    open_path(maze, direction)

    assert path_to_cells(maze, direction) == expected


def test_path_to_cells_accepts_empty_path() -> None:
    """Test conversion of an empty path."""
    maze = make_maze(entry=(0, 0), exit=(4, 4))

    assert path_to_cells(maze, "") == [(0, 0)]


def test_path_to_cells_accepts_a_valid_path_with_a_cycle() -> None:
    """Test conversion of a path that revisits its starting cell."""
    maze = Maze.model_construct(
        width=5,
        height=5,
        entry=(1, 1),
        exit=(1, 1),
        cells=[[15] * 5 for _ in range(5)],
        perfect=True,
        output_file="solver-test.txt",
    )
    open_path(maze, "ESWN")

    assert path_to_cells(maze, "ESWN") == [
        (1, 1),
        (2, 1),
        (2, 2),
        (1, 2),
        (1, 1),
    ]


@pytest.mark.parametrize("path", ["X", "n", " ", "1", ".", "NE!"])
def test_path_to_cells_rejects_invalid_direction_letters(path: str) -> None:
    """Test rejection of invalid direction characters."""
    maze = make_maze()

    with pytest.raises(GenerationError, match="invalid step"):
        path_to_cells(maze, path)


def test_path_to_cells_rejects_crossing_a_wall() -> None:
    """Test rejection of steps across closed walls."""
    maze = make_maze()

    with pytest.raises(GenerationError, match="invalid step 'E'"):
        path_to_cells(maze, "E")


def test_solve_maze_returns_the_empty_path_when_entry_is_exit() -> None:
    """Test that coincident endpoints produce an empty solution."""
    maze = Maze.model_construct(
        width=5,
        height=5,
        entry=(2, 2),
        exit=(2, 2),
        cells=[[15] * 5 for _ in range(5)],
        perfect=True,
        output_file="solver-test.txt",
    )

    assert solve_maze(maze) == ""


@pytest.mark.parametrize(
    ("path", "entry", "exit"),
    [
        ("EE", (0, 0), (2, 0)),
        ("SS", (0, 0), (0, 2)),
        ("WW", (2, 0), (0, 0)),
        ("NN", (0, 2), (0, 0)),
    ],
)
def test_solve_maze_returns_a_reachable_path(
    path: str, entry: Coord, exit: Coord
) -> None:
    """Test solving reachable paths from configurable endpoints."""
    maze = make_maze(entry=entry, exit=exit)
    open_path(maze, path)

    solution = solve_maze(maze)

    assert path_to_cells(maze, solution)[-1] == exit
    assert len(solution) == len(path)


def test_solve_maze_chooses_a_shortest_path() -> None:
    """Test selection of a shortest reachable solution."""
    maze = make_maze(exit=(2, 1))
    open_path(maze, "EES")
    open_path(maze, "SSEEN")

    solution = solve_maze(maze)

    assert solution == "EES"


def test_solve_maze_raises_when_exit_is_unreachable() -> None:
    """Test rejection of mazes whose exit is unreachable."""
    maze = make_maze(exit=(4, 4))

    with pytest.raises(
        GenerationError,
        match="there is no path from the entry to the exit",
    ):
        solve_maze(maze)


def test_solve_maze_does_not_modify_the_maze() -> None:
    """Test that solving leaves maze wall data unchanged."""
    maze = make_maze(exit=(2, 0))
    open_path(maze, "EE")
    before = [row[:] for row in maze.cells]

    solve_maze(maze)

    assert maze.cells == before
