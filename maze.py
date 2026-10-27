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

def has_wall(self, coord: Coord, direction: str) -> bool:
        """Tell if the cell has a closed wall on the given side."""
        bit = DIRS[direction][2]
        return bool(self.cells[coord[1]][coord[0]] & bit)

    def remove_wall(self, coord: Coord, direction: str) -> None:
        """Open the wall between a cell and its neighbour (both sides).

        Raises:
            ValueError: If the neighbour is outside the maze, because
                the external border must always stay closed.
        """
        other = self.neighbor(coord, direction)
        if not self.in_bounds(other):
            raise ValueError("cannot open a wall on the maze border")
        _, _, mine, theirs = DIRS[direction]
        self.cells[coord[1]][coord[0]] &= ~mine
        self.cells[other[1]][other[0]] &= ~theirs

    def add_wall(self, coord: Coord, direction: str) -> None:
        """Close the wall between a cell and its neighbour (both sides)."""
        other = self.neighbor(coord, direction)
        if not self.in_bounds(other):
            return  # the border is already closed
        _, _, mine, theirs = DIRS[direction]
        self.cells[coord[1]][coord[0]] |= mine
        self.cells[other[1]][other[0]] |= theirs

    def open_neighbors(self, coord: Coord) -> list[tuple[str, Coord]]:
        """Return the neighbours reachable without crossing a wall."""
        result: list[tuple[str, Coord]] = []
        for direction in DIRS:
            other = self.neighbor(coord, direction)
            if self.in_bounds(other) and not self.has_wall(coord, direction):
                result.append((direction, other))
        return result

    def to_hex_rows(self) -> list[str]:
        """Return one hexadecimal string per row (output file format)."""
        return ["".join(f"{cell:X}" for cell in row) for row in self.cells]
