"""Maze export.

This module writes hexadecimal wall rows, entry and exit coordinates, the
solution path, and the seed used to generate the maze.
"""
from mazegen.maze import Maze


def export_maze(maze: Maze, solution: str) -> None:
    """Write the maze, metadata and solution to the configured output file.

    Output format:
    - Maze rows as hexadecimal strings.
    - One blank line.
    - Entry coordinates as "x,y".
    - Exit coordinates as "x,y".
    - Solution path with letters N, E, S, W.
    - A blank line and "seed=<value>" when the maze has a generation seed.
    """
    lines = maze.to_hex_rows()
    lines.append("")
    lines.append(f"{maze.entry[0]},{maze.entry[1]}")
    lines.append(f"{maze.exit[0]},{maze.exit[1]}")
    lines.append(solution)
    if maze.seed is not None:
        lines.append("")
        lines.append(f"seed={maze.seed}")

    content = ""
    for line in lines:
        content += line + "\n"

    with open(maze.output_file, "w", encoding="utf-8") as file:
        file.write(content)
