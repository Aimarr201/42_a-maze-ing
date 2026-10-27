from dataclasses import dataclass, field

Coord = tuple[int, int]  # (x, y): x = column, y = row

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8
ALL_WALLS = 15

# letter -> (dx, dy, wall bit in this cell, wall bit in the neighbour)
DIRS: dict[str, tuple[int, int, int, int]] = {
    "N": (0, -1, NORTH, SOUTH),
    "E": (1, 0, EAST, WEST),
    "S": (0, 1, SOUTH, NORTH),
    "W": (-1, 0, WEST, EAST),
}

@dataclass
class Maze:

    width: int
    height: int
    cells: list[list[int]]
    entry: Coord
    exit: Coord
    pattern_cells: set[Coord] = field(default_factory=set)
    seed: int | None = None

    def in_bounds(self, coord: Coord) -> bool:
        x, y = coord
        return 0 <= x < self.width and 0 <= y < self.height

    def neighbor(self, coord: Coord, direction: str) -> Coord:
        dx, dy, _, _ = DIRS[direction]
        return (coord[0] + dx, coord[1] + dy)

    def neighbors(self, coord: Coord) -> list[tuple[str, Coord]]:
        result: list[tuple[str, Coord]] = []
        for direction in DIRS:
            other = self.neighbor(coord, direction)
            if self.in_bounds(other):
                result.append((direction, other))
        return result
