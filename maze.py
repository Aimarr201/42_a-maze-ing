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
