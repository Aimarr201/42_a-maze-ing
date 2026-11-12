
import sys

from display import RenderOptions, supports_color
from menu import interactive_loop
from mazegen.errors import DataValidationError, GenerationError
from mazegen.exporter import export_maze
from mazegen.generator import generate
from mazegen.maze import Maze
from mazegen.pattern import apply_pattern_42
from mazegen.solver import solve_maze


def parse_config(configfile_path: str) -> dict[str, str]:
    config: dict[str, str] = {}

    try:
        with open(configfile_path, "r") as file:
            for line_number, line_content in enumerate(file, start=1):
                line = line_content.partition('#')[0].strip()

                if not line:
                    continue

                if "=" not in line:
                    raise ValueError(
                        f"Error: Invalid configuration format on line "
                        f"{line_number}: '{line}'")

                key = line.split("=")[0].upper().strip()
                value = line.split("=")[1].strip()
                config[key] = value

    except FileNotFoundError as error:
        raise FileNotFoundError(
            f"Error: Configuration file '{configfile_path}' not found") from error
    except PermissionError as error:
        raise PermissionError(
            f"Error: Permission denied reading configuration file "
            f"'{configfile_path}'") from error

    return config


def build_maze(config: dict[str, str]) -> Maze:
    """Convierte el dict de strings del config en una instancia de Maze."""
    required_fields = {
        "WIDTH": "Width",
        "HEIGHT": "Height",
        "ENTRY": "Entry",
        "EXIT": "Exit",
        "OUTPUT_FILE": "Output file",
    }
    missing = []
    for key, label in required_fields.items():
        value = config.get(key)
        if value is None or str(value).strip() == "":
            missing.append(f"{label} is required and must be specified.")

    if missing:
        raise DataValidationError(missing)

    raw_seed = config.get("SEED")
    seed: int | None = None
    if raw_seed is not None and raw_seed.strip() != "":
        seed = int(raw_seed)

    raw_perfect = config.get("PERFECT")
    if raw_perfect is None:
        perfect_value = "true"
    else:
        perfect_value = raw_perfect.strip().lower()
    if perfect_value == "":
        perfect_value = "true"

    return Maze(
        width=int(config["WIDTH"]),
        height=int(config["HEIGHT"]),
        entry=tuple(int(x) for x in config["ENTRY"].split(",")),
        exit=tuple(int(x) for x in config["EXIT"].split(",")),
        output_file=config["OUTPUT_FILE"],
        perfect=perfect_value in ("true", "1", "yes"),
        seed=seed,
    )


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        sys.exit(1)

    try:
        config = parse_config(sys.argv[1])
        maze = build_maze(config)

        pattern_cells = apply_pattern_42(maze.width, maze.height)
        if pattern_cells is not None:
            maze.pattern_cells = pattern_cells
        else:
            print(
                "Pattern 42 cannot be placed in this maze size or would "
                "disconnect it; generating without it."
            )

        options = RenderOptions(use_color=supports_color())
        interactive_loop(maze, options=options)
    except (FileNotFoundError, PermissionError, ValueError) as e:
        print(e)
        sys.exit(1)
    except (DataValidationError, GenerationError) as e:
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()
