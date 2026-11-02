*Este proyecto ha sido creado como parte del currículo de 42 amendibi y luciamar*

---

## Reusable module: `mazegen`

The `mazegen` package contains everything related to the maze itself and
does not depend on the rest of the program (config file, output file or
display), so it can be installed with pip and reused in another project.

| Module | Purpose |
|---|---|
| `maze.py` | The `Maze` data structure: the grid and its walls |
| `pattern.py` | Computes the cells that draw the "42" |
| `algorithms.py` | `carve_dfs`: |
| `generator.py` | `MazeGenerator`: |
| `solver.py` | `solve_maze`: shortest path from the entry to the exit |
| `errors.py` | Custom exceptions (`MazeError` and its children) |

Sigo con readme y subo pr para incorporat cambio
