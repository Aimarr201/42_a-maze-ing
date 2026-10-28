"""Maze data structure: a grid of cells encoded with wall bits.

Each cell is an integer where every bit says if a wall is CLOSED:

    bit 0 (value 1) -> North wall
    bit 1 (value 2) -> East wall
    bit 2 (value 4) -> South wall
    bit 3 (value 8) -> West wall

So 15 (0b1111) is a cell with the four walls closed and 0 is a cell
with no walls at all. This is also the format of the output file.
"""
"""Estructura de datos del laberinto: una cuadrícula de celdas codificadas con bits de muros.

Cada celda es un número entero donde cada bit indica si un muro está CERRADO:

    bit 0 (valor 1) -> Muro Norte
    bit 1 (valor 2) -> Muro Este
    bit 2 (valor 4) -> Muro Sur
    bit 3 (valor 8) -> Muro Oeste

Por lo tanto, 15 (0b1111) es una celda con los cuatro muros cerrados y 0 es una
celda sin muros. Este es también el formato del archivo de salida.
"""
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
    """A maze grid.

        Attributes:
            width: Number of columns.
            height: Number of rows.
            cells: ``cells[y][x]`` is the wall bits of the cell (x, y).
            entry: Coordinates of the entry cell.
            exit: Coordinates of the exit cell.
            pattern_cells: Cells that draw the "42" (always fully closed).
            seed: Seed used to generate the maze.
        """
    """Una cuadrícula de laberinto.

    Atributos:
        width: Número de columnas.
        height: Número de filas.
        cells: ``cells[y][x]`` son los bits de los muros de la celda (x, y).
        entry: Coordenadas de la celda de entrada.
        exit: Coordenadas de la celda de salida.
        pattern_cells: Celdas que dibujan el "42" (siempre completamente cerradas).
        seed: Semilla utilizada para generar el laberinto.
    """
    width: int
    height: int
    cells: list[list[int]]
    entry: Coord
    exit: Coord
    pattern_cells: set[Coord] = field(default_factory=set)
    seed: int | None = None

    def in_bounds(self, coord: Coord) -> bool:
        """Tell if a coordinate is inside the grid."""
        x, y = coord
        return 0 <= x < self.width and 0 <= y < self.height

    def neighbor(self, coord: Coord, direction: str) -> Coord:
        """Return the coordinate next to ``coord`` in ``direction``.

        The result may be outside the grid, check it with ``in_bounds``.
        """
        dx, dy, _, _ = DIRS[direction]
        return (coord[0] + dx, coord[1] + dy)

    def neighbors(self, coord: Coord) -> list[tuple[str, Coord]]:
        """Return every neighbour inside the grid, walls ignored."""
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
