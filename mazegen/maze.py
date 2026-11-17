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
from collections import deque

import os
from pathlib import Path

from pydantic import BaseModel, Field, model_validator

from mazegen.errors import DataValidationError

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


class Maze(BaseModel):
    """A maze grid.

        Attributes:
            width: Number of columns.
            height: Number of rows.
            cells: ``cells[y][x]`` is the wall bits of the cell (x, y).
            entry: Coordinates of the entry cell.
            exit: Coordinates of the exit cell.
            pattern_cells: Cells that draw the "42" (always fully closed).
            seed: Seed used to generate the maze.
            perfect: Whether the generated maze is perfect.
            output_file: File used to export the maze.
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
        perfect: Indica si el laberinto generado es perfecto.
        output_file: Archivo para exportar el laberinto.
    """
    width: int
    height: int
    cells: list[list[int]] = Field(default_factory=list)
    entry: Coord
    exit: Coord
    pattern_cells: set[Coord] = Field(default_factory=set)
    seed: int | None = None
    perfect: bool = True
    algorithm: str = "backtracker"
    output_file: str

    @model_validator(mode="after")
    def validate_model(self) -> "Maze":
        errors: list[str] = []

        if not (5 <= self.width <= 50):
            errors.append(f"Width must be between 5 and 50 (got {self.width}).")

        if not (5 <= self.height <= 50):
            errors.append(f"Height must be between 5 and 50 (got {self.height}).")

        if not (0 <= self.entry[0] < self.width and 0 <= self.entry[1] < self.height):
            errors.append(f"Entry coordinates {self.entry} are out of bounds.")

        if not (0 <= self.exit[0] < self.width and 0 <= self.exit[1] < self.height):
            errors.append(f"Exit coordinates {self.exit} are out of bounds.")

        if self.entry == self.exit:
            errors.append("Entry and exit coordinates cannot be the same.")

        if self.algorithm not in {"backtracker", "prim"}:
            errors.append(
                "Algorithm must be 'backtracker' or 'prim' "
                f"(got {self.algorithm!r})."
            )

        self.cells = [[ALL_WALLS for _ in range(self.width)] for _ in range(self.height)]

        for y, row in enumerate(self.cells):
            for x, cell in enumerate(row):
                if cell < 0 or cell > ALL_WALLS:
                    errors.append(f"Cell ({x}, {y}) has an invalid wall mask: {cell}.")

        if "../" in str(self.output_file):
            errors.append("Output file path cannot contain parent traversal '../'.")

        if not self.output_file.endswith(".txt"):
            errors.append("Output file must have a valid extension .txt.")
        else:
            file_path = Path(self.output_file)
            if file_path.exists() and not os.access(file_path, os.W_OK):
                errors.append(f"Output file '{self.output_file}' exists but is not writable.")

        if errors:
            raise DataValidationError(errors)

        return self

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


    def has_valid_layout(self) -> bool:
        """Return whether the maze satisfies its layout constraints.

        The outer borders must be closed, every playable cell must be
        reachable from the entry, and no fully open 3x3 area is allowed. A
        2x3 or 3x2 open area is the largest permitted area. Pattern cells are
        blocked and are excluded from the playable graph.

        For a perfect maze, the playable-cell graph must have exactly one
        fewer edge than cells. This guarantees that it is connected, contains
        no loops, and has a unique path between any two cells.

        For a non-perfect maze, the playable-cell graph must contain at least
        two independent cycles. Every playable cell must have at least two
        accessible neighbours, so it has at most two walls, including border
        walls. This keeps the four corners and the centre playable and
        disallows dead ends.
        """
        if (
            len(self.cells) != self.height
            or any(len(row) != self.width for row in self.cells)
        ):
            return False

        if any(
            not isinstance(cell, int) or cell < 0 or cell > ALL_WALLS
            for row in self.cells
            for cell in row
        ):
            return False

        if (
            not self.in_bounds(self.entry)
            or not self.in_bounds(self.exit)
            or self.entry == self.exit
            or self.entry in self.pattern_cells
            or self.exit in self.pattern_cells
            or any(not self.in_bounds(coord) for coord in self.pattern_cells)
        ):
            return False

        for coord in self.pattern_cells:
            if self.cells[coord[1]][coord[0]] != ALL_WALLS:
                return False

        playable_cells = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.pattern_cells
        }

        for x in range(self.width):
            if not self.cells[0][x] & NORTH:
                return False
            if not self.cells[self.height - 1][x] & SOUTH:
                return False
        for y in range(self.height):
            if not self.cells[y][0] & WEST:
                return False
            if not self.cells[y][self.width - 1] & EAST:
                return False

        for y in range(self.height):
            for x in range(self.width):
                coord = (x, y)
                for direction in ("E", "S"):
                    other = self.neighbor(coord, direction)
                    if not self.in_bounds(other):
                        continue
                    _, _, mine, theirs = DIRS[direction]
                    if bool(self.cells[y][x] & mine) != bool(
                        self.cells[other[1]][other[0]] & theirs
                    ):
                        return False

        for y in range(self.height - 2):
            for x in range(self.width - 2):
                horizontal_open = all(
                    not self.has_wall((x + offset_x, y + offset_y), "E")
                    for offset_y in range(3)
                    for offset_x in range(2)
                )
                vertical_open = all(
                    not self.has_wall((x + offset_x, y + offset_y), "S")
                    for offset_y in range(2)
                    for offset_x in range(3)
                )
                if horizontal_open and vertical_open:
                    return False

        visited: set[Coord] = {self.entry}
        pending: deque[Coord] = deque([self.entry])
        while pending:
            current = pending.popleft()
            for _, other in self.open_neighbors(current):
                if other in playable_cells and other not in visited:
                    visited.add(other)
                    pending.append(other)

        if len(visited) != len(playable_cells):
            return False

        open_edges = sum(
            not self.has_wall((x, y), direction)
            for y in range(self.height)
            for x in range(self.width)
            for direction in ("E", "S")
            if (x, y) in playable_cells
        )
        if self.perfect:
            if open_edges != len(playable_cells) - 1:
                return False
        else:
            if open_edges < len(playable_cells) + 1:
                return False
            if any(
                len(self.open_neighbors((x, y))) < 2
                for y in range(self.height)
                for x in range(self.width)
                if (x, y) in playable_cells
                and not any(
                    n in self.pattern_cells
                    for _, n in self.neighbors((x, y))
                )
            ):
                return False

        return True

    def to_hex_rows(self) -> list[str]:
        """Return one hexadecimal string per row (output file format)."""
        return ["".join(f"{cell:X}" for cell in row) for row in self.cells]
