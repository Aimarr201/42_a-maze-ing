"""Maze solver: shortest path from the entry to the exit (BFS)."""

from collections import deque

from mazegen.errors import GenerationError
from mazegen.maze import Coord, Maze


def solve_maze(maze: Maze) -> str:
    """Find the shortest path from the entry to the exit.

    It uses a BFS (breadth-first search): it explores the cells in
    rings, first the ones at distance 1 from the entry, then the ones at
    distance 2, and so on. The first time it reaches the exit, it did it
    with the fewest possible steps.

    For each cell it remembers where it came from (``came_from``), so
    the path can be rebuilt walking back from the exit.

    Args:
        maze: A generated maze.

    Returns:
        The path as a string of the letters N, E, S, W, for example
        ``"SSEEN"``.

    Raises:
        GenerationError: If the exit cannot be reached from the entry.
    """
    # cell -> (previous cell, letter of the step that arrived here)
    came_from: dict[Coord, tuple[Coord, str]] = {}
    visited: set[Coord] = {maze.entry}
    queue: deque[Coord] = deque([maze.entry])

    while queue:
        current = queue.popleft()
        if current == maze.exit:
            break
        for direction, other in maze.open_neighbors(current):
            if other not in visited:
                visited.add(other)
                came_from[other] = (current, direction)
                queue.append(other)

    if maze.exit not in visited:
        raise GenerationError("there is no path from the entry to the exit")

    letters: list[str] = []
    cell = maze.exit
    while cell != maze.entry:
        cell, letter = came_from[cell]
        letters.append(letter)
    letters.reverse()
    return "".join(letters)


def path_to_cells(maze: Maze, path: str) -> list[Coord]:
    """Convert a path of letters into the list of cells it visits.

    Useful to draw the solution. The list starts at the entry and
    includes the last cell.

    Args:
        maze: The maze the path belongs to.
        path: Letters N, E, S, W, as returned by ``solve_maze``.

    Returns:
        The visited cells, in order.

    Raises:
        GenerationError: If a step crosses a wall or leaves the maze.
    """
    cells: list[Coord] = [maze.entry]
    for letter in path:
        current = cells[-1]
        if letter not in "NESW" or maze.has_wall(current, letter):
            raise GenerationError(f"invalid step {letter!r} at {current}")
        cells.append(maze.neighbor(current, letter))
    return cells
