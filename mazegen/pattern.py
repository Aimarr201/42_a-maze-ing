"""The "42" pattern: fully closed cells drawn in the middle of the maze."""

from collections import deque

from mazegen.maze import ALL_WALLS, Coord, Maze

# "X" = closed cell that belongs to the pattern, "." = normal cell.
# The digits are 3 cells wide, with one free column between them.
DIGIT_4 = ("X.X", "X.X", "XXX", "..X", "..X")
DIGIT_2 = ("XXX", "..X", "XXX", "X..", "XXX")
PATTERN_ROWS = tuple(f"{a}.{b}" for a, b in zip(DIGIT_4, DIGIT_2))
PATTERN_WIDTH = len(PATTERN_ROWS[0])  # 7
PATTERN_HEIGHT = len(PATTERN_ROWS)  # 5


def pattern_42_cells(maze: Maze) -> set[Coord] | None:
    """Return the cells of the "42" centred in the maze.

    The free column between the 4 and the 2 is placed on the central cell
    (width // 2, height // 2), so the centre of the maze is never closed.

    Returns:
        The set of pattern cells, or None if the maze is too small.
    """
    origin_x = maze.width // 2 - PATTERN_WIDTH // 2
    origin_y = maze.height // 2 - PATTERN_HEIGHT // 2
    fits = (
        origin_x >= 0
        and origin_y >= 0
        and origin_x + PATTERN_WIDTH <= maze.width
        and origin_y + PATTERN_HEIGHT <= maze.height
    )
    if not fits:
        return None
    cells: set[Coord] = set()
    for row_index, row in enumerate(PATTERN_ROWS):
        for col_index, char in enumerate(row):
            if char == "X":
                cells.add((origin_x + col_index, origin_y + row_index))
    return cells


def keeps_maze_connected(maze: Maze, blocked: set[Coord]) -> bool:
    """Check that every non-blocked cell can still reach all the others.

    A flood fill (BFS) ignores walls and only avoids the blocked cells. If it
    does not reach every free cell, the pattern would leave isolated cells.
    """
    free_total = maze.width * maze.height - len(blocked)
    start = next(
        (
            (x, y)
            for y in range(maze.height)
            for x in range(maze.width)
            if (x, y) not in blocked
        ),
        None,
    )
    if start is None:
        return False
    seen = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for _, other in maze.neighbors(current):
            if other not in blocked and other not in seen:
                seen.add(other)
                queue.append(other)
    return len(seen) == free_total


def apply_pattern_42(maze: Maze) -> bool:
    """Apply the "42" pattern to the maze, if it is safe to do so.

    The pattern is NOT applied when:
        - the maze is too small,
        - the entry or the exit lie inside the pattern,
        - the pattern would disconnect the maze.

    On success, ``maze.pattern_cells`` is filled and those cells are fully
    closed.

    Returns:
        True if the pattern was applied, False otherwise.
    """
    blocked = pattern_42_cells(maze)
    if blocked is None:
        return False
    if maze.entry in blocked or maze.exit in blocked:
        return False
    if not keeps_maze_connected(maze, blocked):
        return False

    maze.pattern_cells = blocked
    for x, y in blocked:
        maze.cells[y][x] = ALL_WALLS
    return True
