from mazegen.maze import Maze


def count_loops(maze: Maze) -> int:
    nodes = 0
    edges = 0
    for y in range(maze.height):
        for x in range(maze.width):
            if (x, y) in maze.pattern_cells:
                continue                      # las celdas del "42" no cuentan
            nodes += 1
            if x + 1 < maze.width and not maze.has_wall((x, y), "E"):
                edges += 1
            if y + 1 < maze.height and not maze.has_wall((x, y), "S"):
                edges += 1
    return edges - nodes + 1
