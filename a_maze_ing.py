
import sys

from mazegen.maze import Maze, DataValidationError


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
    """Convierte el dict de strings del config en una instancia de Maze.

    Como se inicializa desde `main`, todos los campos necesarios deben venir
    definidos en el archivo de configuración; si faltan, se reportan como errores
    de validación con mensajes claros.
    """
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
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()
