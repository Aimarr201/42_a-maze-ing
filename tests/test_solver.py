import pytest

from mazegen.errors import GenerationError
from mazegen.maze import Coord, Maze
from mazegen.solver import path_to_cells, solve_maze


def make_maze(entry: Coord = (0, 0), exit: Coord = (4, 4)) -> Maze:
    return Maze(
        width=5,
        height=5,
        entry=entry,
        exit=exit,
        perfect=True,
        output_file="solver-test.txt",
    )


def open_path(maze: Maze, path: str) -> None:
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
    maze = make_maze(entry=(2, 2), exit=expected[-1])
    open_path(maze, direction)

    assert path_to_cells(maze, direction) == expected


def test_path_to_cells_accepts_empty_path() -> None:
    maze = make_maze(entry=(0, 0), exit=(4, 4))

    assert path_to_cells(maze, "") == [(0, 0)]


def test_path_to_cells_accepts_a_valid_path_with_a_cycle() -> None:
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
    maze = make_maze()

    with pytest.raises(GenerationError, match="invalid step"):
        path_to_cells(maze, path)


def test_path_to_cells_rejects_crossing_a_wall() -> None:
    maze = make_maze()

    with pytest.raises(GenerationError, match="invalid step 'E'"):
        path_to_cells(maze, "E")


@pytest.mark.parametrize("direction", ["N", "E", "S", "W"])
def test_path_to_cells_rejects_leaving_the_maze(direction: str) -> None:
    entry_by_direction = {
        "N": (2, 0),
        "E": (4, 2),
        "S": (2, 4),
        "W": (0, 2),
    }
    maze = make_maze(entry=entry_by_direction[direction], exit=(2, 2))
    maze.cells[maze.entry[1]][maze.entry[0]] = 0

    with pytest.raises(GenerationError, match="invalid step"):
        path_to_cells(maze, direction)


def test_solve_maze_returns_the_empty_path_when_entry_is_exit() -> None:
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
    maze = make_maze(entry=entry, exit=exit)
    open_path(maze, path)

    solution = solve_maze(maze)

    assert path_to_cells(maze, solution)[-1] == exit
    assert len(solution) == len(path)


def test_solve_maze_chooses_a_shortest_path() -> None:
    maze = make_maze(exit=(2, 1))
    open_path(maze, "EES")
    open_path(maze, "SSEEN")

    solution = solve_maze(maze)

    assert solution == "EES"


def test_solve_maze_raises_when_exit_is_unreachable() -> None:
    maze = make_maze(exit=(4, 4))

    with pytest.raises(
        GenerationError,
        match="there is no path from the entry to the exit",
    ):
        solve_maze(maze)


def test_solve_maze_does_not_modify_the_maze() -> None:
    maze = make_maze(exit=(2, 0))
    open_path(maze, "EE")
    before = [row[:] for row in maze.cells]

    solve_maze(maze)

    assert maze.cells == before
