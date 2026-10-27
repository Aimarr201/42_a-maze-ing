
import sys

def parse_config(configfile_path: str) -> dict[str, str]:
    config: dict[str, str] = {}

    try:
        with open(configfile_path, "r") as file:
            for line_number, line_content in enumerate(file, start=1):
                line = line_content.partition('#')[0].strip()

                if not line
                    continue

                if "=" not in line:
                    raise ValueError(
                        f"Error: Invalid configuration format on line "
                        f"{line_number}: '{line}'")

                key = line.split("=")[0].upper().rstrip()
                value = line.split("=")[1].lstrip()

                if not key:
                    raise ValueError(
                        f"Error: Empty key on line {line_number}")

                if key in config:
                    raise ValueError(
                        f"Error: Duplicate parameter '{key}' in "
                        f"configuration file")

                config[key] = value

    except FileNotFoundError as error:
        raise FileNotFoundError(
            f"Error: Configuration file '{configfile_path}' not found") from error
    except PermissionError as error:
        raise PermissionError(
            f"Error: Permission denied reading configuration file "
            f"'{configfile_path}'") from error

    return config


def main() -> None

    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        sys.exit(1)

    try:
        maze = parse_config(sys.argv[1])
        validate_config(maze)
    except DataValidationError as e:
        for i, error in enumerate(e.errors, start=1):
            print(f"{i}. {error}")




if __name__ == "__main__"
    main()
