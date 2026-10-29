"""Tests for the BFS solver."""

import pytest

from mazegen.errors import GenerationError
from mazegen.maze import Coord, Maze
from mazegen.solver import path_to_cells, solve_maze


def closed_maze(width: int, height: int, exit: Coord) -> Maze:
    """Build a maze with every wall closed (nothing is reachable)."""
    return Maze(
        width=width,
        height=height,
        entry=(0, 0),
        exit=exit,
        perfect=True,
        output_file="maze.txt",
    )


def open_maze(width: int, height: int, exit: Coord) -> Maze:
    """Build a maze with every interior wall open (lots of loops)."""
    maze = closed_maze(width, height, exit)
    for y in range(height):
        for x in range(width):
            if x + 1 < width:
                maze.remove_wall((x, y), "E")
            if y + 1 < height:
                maze.remove_wall((x, y), "S")
    return maze


def snake_maze(size: int) -> Maze:
    """Build a perfect maze: one long corridor that zigzags."""
    maze = closed_maze(size, size, exit=(size - 1, size - 1))
    for y in range(size):
        for x in range(size - 1):
            maze.remove_wall((x, y), "E")
        if y + 1 < size:
            maze.remove_wall((size - 1 if y % 2 == 0 else 0, y), "S")
    return maze

def test_straight_corridor() -> None:
    """In an open grid the shortest path goes straight."""
    maze = open_maze(5, 5, exit=(4, 0))
    assert solve_maze(maze) == "EEEE"


def test_shortest_path_length_in_open_grid() -> None:
    """Corner to corner needs (width-1) + (height-1) steps."""
    maze = open_maze(6, 5, exit=(5, 4))
    assert len(solve_maze(maze)) == 5 + 4

def test_goes_around_a_wall() -> None:
    """With a wall in the way, BFS finds the shortest detour."""
    maze = open_maze(5, 5, exit=(4, 0))
    maze.add_wall((1, 0), "E")  # block the straight way
    path = solve_maze(maze)
    cells = path_to_cells(maze, path)
    assert len(path) == 6  # one step down, the corridor, one step up
    assert cells[0] == maze.entry and cells[-1] == maze.exit


def test_snake_has_a_single_long_path() -> None:
    """In a zigzag corridor the path visits every cell."""
    maze = snake_maze(5)
    path = solve_maze(maze)
    assert len(path) == 5 * 5 - 1
    assert len(set(path_to_cells(maze, path))) == 25


def test_unreachable_exit_raises() -> None:
    """A closed maze has no solution: clear error, not a crash."""
    maze = closed_maze(5, 5, exit=(4, 4))
    with pytest.raises(GenerationError):
        solve_maze(maze)


def test_path_to_cells_rejects_wall_crossing() -> None:
    """A path through a wall or with a bad letter is an error."""
    maze = closed_maze(5, 5, exit=(4, 4))
    with pytest.raises(GenerationError):
        path_to_cells(maze, "E")
    with pytest.raises(GenerationError):
        path_to_cells(maze, "X")
