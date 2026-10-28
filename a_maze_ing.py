
import sys

from mazegen.generator import Maze, DataValidationError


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
    return Maze(
        width=int(config["WIDTH"]),
        height=int(config["HEIGHT"]),
        entry=tuple(int(x) for x in config["ENTRY"].split(",")),
        exit=tuple(int(x) for x in config["EXIT"].split(",")),
        output_file=config.get("OUTPUT_FILE", "maze.txt"),
        perfect=config.get("PERFECT", "True").lower() in ("true", "1", "yes"),
    )


def main() -> None:

    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        sys.exit(1)

    try:
        config = parse_config(sys.argv[1])
        maze = build_maze(config)
    except (FileNotFoundError, PermissionError, ValueError) as e:
        print(e)
        sys.exit(1)
    except DataValidationError as e:
        for i, error in enumerate(e.errors, start=1):
            print(f"{i}. {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
