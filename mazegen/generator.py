"""Maze generation algorithm (iterative recursive backtracker).

The generator is a Python generator: it yields a ``Step`` after every
change made to the maze, so a visualizer can redraw the grid between
steps. If you do not need to animate, use ``generate`` which consumes
the whole generator at once.

Usage (animated):

    for step in generate_steps(maze):
        draw(maze, step)
        time.sleep(0.02)

Usage (instant):

    generate(maze)

Rules:
    * The maze starts with every wall closed (``Maze`` already does it).
    * Pattern cells ("42") are never opened.
    * Perfect maze: spanning tree, a single path between any two cells.
    * Not perfect: loops are added and every cell (except pattern cells)
      ends with at most 2 closed walls, so there are no dead ends.
"""
import random
from typing import Iterator, NamedTuple

from mazegen.errors import GenerationError
from mazegen.maze import ALL_WALLS, Coord, Maze


class Step(NamedTuple):
    """One visible step of the generation.

    Attributes:
        kind: ``"carve"`` (a wall of the DFS was opened),
            ``"backtrack"`` (the DFS goes back to a previous cell),
            ``"extra"`` (extra wall opened to make a loop) or
            ``"deadend"`` (wall opened to respect the max of 2 walls).
        cell: Cell where the algorithm currently is.
        other: Neighbour involved in the step (None for backtrack).
    """
    kind: str
    cell: Coord
    other: Coord | None = None


def _make_rng(maze: Maze) -> random.Random:
    """Build the random generator, creating a seed if there is none."""
    if maze.seed is None:
        maze.seed = random.randrange(2**32)
    return random.Random(maze.seed)


def _wall_count(maze: Maze, coord: Coord) -> int:
    """Return the number of closed walls of a cell."""
    return maze.cells[coord[1]][coord[0]].bit_count()


def _unvisited_neighbors(
    maze: Maze, coord: Coord, visited: set[Coord]
) -> list[tuple[str, Coord]]:
    """Neighbours not visited yet. Pattern cells are already in visited."""
    return [
        (direction, other)
        for direction, other in maze.neighbors(coord)
        if other not in visited
    ]


def _backtracker(maze: Maze, rng: random.Random) -> Iterator[Step]:
    """Carve a perfect spanning maze with recursive backtracking.

    Args:
        maze: Maze to modify by opening walls.  Generation begins at entry.
        rng: Reproducible random-number generator used to choose neighbors.

    Yields:
        A generation step for every wall carved or every backtracking move.
        Pattern cells remain in the visited set and are therefore never carved
        into.
    """
    visited: set[Coord] = set(maze.pattern_cells)
    start = maze.entry
    visited.add(start)
    stack: list[Coord] = [start]

    while stack:
        current = stack[-1]
        options = _unvisited_neighbors(maze, current, visited)

        if not options:
            stack.pop()
            if stack:
                yield Step("backtrack", stack[-1])
            continue

        direction, nxt = rng.choice(options)
        maze.remove_wall(current, direction)
        visited.add(nxt)
        stack.append(nxt)
        yield Step("carve", current, nxt)


def _prim(maze: Maze, rng: random.Random) -> Iterator[Step]:
    """Carve a perfect spanning maze with randomized Prim's algorithm.

    Args:
        maze: Maze to modify in place by connecting frontier cells.
        rng: Reproducible random generator used to select frontier edges.

    Yields:
        A ``Step`` every time a new unvisited cell is joined to the maze.
        Pattern cells are excluded from the visited frontier.
    """
    visited: set[Coord] = set(maze.pattern_cells)
    visited.add(maze.entry)
    frontier: list[tuple[Coord, str, Coord]] = [
        (maze.entry, direction, other)
        for direction, other in maze.neighbors(maze.entry)
        if other not in visited
    ]

    while frontier:
        index = rng.randrange(len(frontier))
        current, direction, nxt = frontier.pop(index)
        if nxt in visited:
            continue

        maze.remove_wall(current, direction)
        visited.add(nxt)
        yield Step("carve", current, nxt)
        frontier.extend(
            (nxt, next_direction, other)
            for next_direction, other in maze.neighbors(nxt)
            if other not in visited
        )


def _opens_big_area(maze: Maze, coord: Coord, direction: str) -> bool:
    """Check whether opening a wall leaves a fully open 2×2 block.

    Return True if removing the wall between *coord* and its neighbour in
    *direction* would create a wide area (not a corridor).
    """
    x, y = coord
    if direction in ("E", "W"):
        left = x if direction == "E" else x - 1
        origins = [(left, y - 1), (left, y)]
    else:
        top = y if direction == "S" else y - 1
        origins = [(x - 1, top), (x, top)]

    for ox, oy in origins:
        if not (0 <= ox and ox + 1 < maze.width
                and 0 <= oy and oy + 1 < maze.height):
            continue
        if (
            not maze.has_wall((ox, oy), "E")
            and not maze.has_wall((ox, oy), "S")
            and not maze.has_wall((ox, oy + 1), "E")
            and not maze.has_wall((ox + 1, oy), "S")
        ):
            return True
    return False


def _add_loops(maze: Maze, rng: random.Random, ratio: float) -> Iterator[Step]:
    """Open extra walls so the maze has several paths (not perfect)."""
    candidates: list[tuple[Coord, str, Coord]] = []
    for y in range(maze.height):
        for x in range(maze.width):
            coord = (x, y)
            if coord in maze.pattern_cells:
                continue
            for direction in ("E", "S"):
                other = maze.neighbor(coord, direction)
                if (
                    maze.in_bounds(other)
                    and other not in maze.pattern_cells
                    and maze.has_wall(coord, direction)
                ):
                    candidates.append((coord, direction, other))

    rng.shuffle(candidates)
    amount = int(len(candidates) * ratio)

    for coord, direction, other in candidates[:amount]:
        maze.remove_wall(coord, direction)
        if _opens_big_area(maze, coord, direction):
            maze.add_wall(coord, direction)
            continue
        yield Step("extra", coord, other)


def _limit_walls(maze: Maze, rng: random.Random) -> Iterator[Step]:
    """Make every cell (except pattern cells) have at most 2 walls.

    Cells with 3 walls (dead ends) get one more wall opened. Opening a
    wall never adds walls to another cell, so one pass is enough.

    For each cell the candidates are tried in this order of preference:
    neighbours that also have too many walls first (one opening fixes
    two cells), and never an opening that creates a 2x2 open block. If
    every candidate would create a 2x2 block, the limit of walls wins
    over the 2x2 rule and one of them is opened anyway.
    """
    cells = [
        (x, y)
        for y in range(maze.height)
        for x in range(maze.width)
        if (x, y) not in maze.pattern_cells
    ]
    rng.shuffle(cells)

    for coord in cells:
        while _wall_count(maze, coord) > 2:
            options = [
                (direction, other)
                for direction, other in maze.neighbors(coord)
                if other not in maze.pattern_cells
                and maze.has_wall(coord, direction)
            ]
            if not options:
                break

            rng.shuffle(options)

            preferred: list[tuple[str, Coord]] = []
            fallback: list[tuple[str, Coord]] = []
            for direction, other in options:
                if _wall_count(maze, other) > 2:
                    preferred.append((direction, other))
                else:
                    fallback.append((direction, other))
            options = preferred + fallback

            chosen: tuple[str, Coord] | None = None
            for direction, other in options:
                maze.remove_wall(coord, direction)
                if _opens_big_area(maze, coord, direction):
                    maze.add_wall(coord, direction)
                    continue
                chosen = (direction, other)
                break

            if chosen is None:
                direction, other = options[0]
                maze.remove_wall(coord, direction)
                chosen = (direction, other)

            yield Step("deadend", coord, chosen[1])


def generate_steps(
    maze: Maze, loop_ratio: float = 0.1, max_attempts: int = 100
) -> Iterator[Step]:
    """Generate the maze step by step, retrying until it has a valid layout.

    The maze is modified in place and a ``Step`` is yielded after each
    change, so the maze is always in a drawable state when you receive it.
    If the generated layout is invalid, generation restarts from scratch.

    Args:
        maze: Maze to fill (uses entry, pattern_cells, seed and perfect).
        loop_ratio: Fraction of the remaining walls opened when the maze
            is not perfect. Ignored if ``maze.perfect`` is True.
        max_attempts: Maximum generation attempts before giving up.

    Yields:
        One ``Step`` per change.

    Raises:
        GenerationError: If a valid layout cannot be generated within
            max_attempts.
    """
    rng = _make_rng(maze)

    for _ in range(max_attempts):
        maze.cells = [
            [ALL_WALLS] * maze.width for _ in range(maze.height)
        ]

        if maze.algorithm == "backtracker":
            yield from _backtracker(maze, rng)
        elif maze.algorithm == "prim":
            yield from _prim(maze, rng)
        else:
            raise GenerationError(
                f"Unknown maze generation algorithm: {maze.algorithm!r}"
            )

        if not maze.perfect:
            yield from _add_loops(maze, rng, loop_ratio)
            yield from _limit_walls(maze, rng)

        if maze.has_valid_layout():
            return

    raise GenerationError(
        f"Could not generate a valid maze layout "
        f"after {max_attempts} attempts."
    )


def generate(
    maze: Maze, loop_ratio: float = 0.1, max_attempts: int = 100
) -> None:
    """Generate a complete valid maze without exposing intermediate steps.

    Args:
        maze: Maze model to reset and populate in place.
        loop_ratio: Fraction of eligible walls opened for a non-perfect maze.
        max_attempts: Maximum number of complete generation retries.

    Side Effects:
        Consumes ``generate_steps`` and updates the maze wall grid until a
        valid layout is produced or generation raises ``GenerationError``.

    Raises:
        GenerationError: If no valid layout is produced within
            ``max_attempts``.
    """
    for _ in generate_steps(maze, loop_ratio, max_attempts=max_attempts):
        pass


class MazeGenerator:
    """Coordinate maze creation, pattern placement, solving and export.

    This class wraps every generation step into a single reusable object
    that can be instantiated with custom parameters and used from any
    external project that imports the ``mazegen`` package.

    Attributes:
        maze: The underlying ``Maze`` model.
        solution: The solution path after generation, or an empty string.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: Coord,
        exit: Coord,
        output_file: str,
        *,
        perfect: bool = True,
        algorithm: str = "backtracker",
        seed: int | None = None,
        loop_ratio: float = 0.1,
        max_attempts: int = 100,
    ) -> None:
        """Create a generator with the given maze parameters.

        Args:
            width: Number of columns (5–50).
            height: Number of rows (5–50).
            entry: Coordinates of the entry cell.
            exit: Coordinates of the exit cell.
            output_file: Destination path for the exported maze.
            perfect: True for a perfect (no-loop) maze, False for Pac-Man.
            algorithm: ``"backtracker"`` or ``"prim"``.
            seed: Optional seed for reproducible generation.
            loop_ratio: Fraction of walls opened in non-perfect mode.
            max_attempts: Maximum retries before raising an error.
        """
        self.maze = Maze(
            width=width,
            height=height,
            entry=entry,
            exit=exit,
            output_file=output_file,
            perfect=perfect,
            algorithm=algorithm,
            seed=seed,
        )
        self._loop_ratio = loop_ratio
        self._max_attempts = max_attempts
        self.solution: str = ""

    def apply_pattern(self) -> bool:
        """Place the '42' pattern in the centre of the maze.

        Returns:
            True if the pattern was applied, False if it could not fit.
        """
        from mazegen.pattern import apply_pattern_42

        return apply_pattern_42(self.maze)

    def generate(self) -> None:
        """Generate the maze, retrying until a valid layout is produced.

        Raises:
            GenerationError: If no valid layout is achieved within the
                configured number of attempts.
        """
        generate(
            self.maze,
            loop_ratio=self._loop_ratio,
            max_attempts=self._max_attempts,
        )

    def generate_steps(self) -> Iterator[Step]:
        """Generate the maze step by step for animation.

        Yields:
            One ``Step`` per change applied to the maze grid.

        Raises:
            GenerationError: If no valid layout is achieved.
        """
        yield from generate_steps(
            self.maze,
            loop_ratio=self._loop_ratio,
            max_attempts=self._max_attempts,
        )

    def solve(self) -> str:
        """Find the shortest path from entry to exit and store it.

        Returns:
            The solution as a string of N, E, S, W letters.

        Raises:
            GenerationError: If the exit is unreachable.
        """
        from mazegen.solver import solve_maze

        self.solution = solve_maze(self.maze)
        return self.solution

    def export(self) -> None:
        """Export the maze and its solution to the configured output file.

        If ``solve`` has not been called yet, it is called automatically.
        """
        from mazegen.exporter import export_maze

        if not self.solution:
            self.solve()
        export_maze(self.maze, self.solution)
