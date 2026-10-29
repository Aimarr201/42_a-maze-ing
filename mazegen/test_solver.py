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
