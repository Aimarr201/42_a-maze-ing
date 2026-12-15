"""Public package interface for the mazegen library.

This module exposes the core symbols of the project so users can import the
package as a normal Python package instead of reaching into implementation
modules directly.
"""

from .errors import DataValidationError, GenerationError, MazeError
from .exporter import export_maze
from .generator import MazeGenerator, Step, generate, generate_steps
from .maze import Coord, Maze
from .pattern import apply_pattern_42
from .solver import path_to_cells, solve_maze

__version__ = "1.0.0"

__all__ = [
    "Coord",
    "DataValidationError",
    "GenerationError",
    "MazeGenerator",
    "Maze",
    "MazeError",
    "Step",
    "apply_pattern_42",
    "export_maze",
    "generate",
    "generate_steps",
    "path_to_cells",
    "solve_maze",
    "__version__",
]
