
"""Command-line entry point for the A-Maze-Ing project.

This module connects configuration parsing, maze construction, terminal
rendering, and the interactive menu.  It also translates domain and file
errors into concise messages suitable for command-line users.
"""

import sys

from display import RenderOptions, supports_color
from menu import interactive_loop
from mazegen.errors import DataValidationError, MazeError
from mazegen.maze import Maze


def parse_config(config_path: str) -> dict[str, str]:
    """Parse a maze configuration file.

    Args:
        config_path: Path to the configuration file.

    Returns:
        Configuration values keyed by normalized uppercase names.

    Raises:
        FileNotFoundError: If the configuration file does not exist.
        PermissionError: If the file cannot be read.
        ValueError: If a line has an invalid configuration format.
    """
    config: dict[str, str] = {}

    try:
        with open(config_path, "r") as file:
            for line_number, line_content in enumerate(file, start=1):
                line = line_content.partition('#')[0].strip()

                if not line:
                    continue

                if "=" not in line:
                    raise ValueError(
                        f"Error: Invalid configuration format on line "
                        f"{line_number}: '{line}'")

                key, value = line.split("=", 1)
                key = key.upper().strip()
                value = value.strip()

                if not key:
                    raise ValueError(
                        f"Error: Empty key on line "
                        f"{line_number}: '{line_content.strip()}'")

                config[key] = value

    except FileNotFoundError as error:
        raise FileNotFoundError(
            f"Error: Configuration file '{config_path}' not found") from error
    except PermissionError as error:
        raise PermissionError(
            f"Error: Permission denied reading configuration file "
            f"'{config_path}'") from error

    return config


def build_maze(config: dict[str, str]) -> Maze:
    """Build a maze model from a configuration dictionary.

    Args:
        config: Configuration values with normalized uppercase keys.

    Returns:
        A validated maze model.

    Raises:
        DataValidationError: If required fields or maze values are invalid.
        ValueError: If numeric or coordinate values cannot be parsed.
    """
    required_fields = {
        "WIDTH": "Width",
        "HEIGHT": "Height",
        "ENTRY": "Entry",
        "EXIT": "Exit",
        "PERFECT": "Perfect",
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

    entry_parts = config["ENTRY"].split(",")
    exit_parts = config["EXIT"].split(",")
    if len(entry_parts) != 2 or len(exit_parts) != 2:
        raise ValueError("Entry and exit coordinates must use x,y format")
    entry_raw = (int(entry_parts[0].strip()), int(entry_parts[1].strip()))
    exit_raw = (int(exit_parts[0].strip()), int(exit_parts[1].strip()))

    accepted_true = ("true", "1", "yes")
    accepted_false = ("false", "0", "no")
    accepted_perfect = accepted_true + accepted_false

    perfect_value = config["PERFECT"].strip().lower()
    if perfect_value not in accepted_perfect:
        raise DataValidationError(
            [f"Perfect must be a boolean value "
             f"({', '.join(accepted_perfect)}) "
             f"(got '{config['PERFECT'].strip()}')."]
        )

    algorithm = config.get("ALGORITHM", "backtracker").strip().lower()

    return Maze(
        width=int(config["WIDTH"]),
        height=int(config["HEIGHT"]),
        entry=(entry_raw[0], entry_raw[1]),
        exit=(exit_raw[0], exit_raw[1]),
        output_file=config["OUTPUT_FILE"],
        perfect=perfect_value in accepted_true,
        algorithm=algorithm,
        seed=seed,
    )


def main() -> None:
    """Run the command-line application.

    Raises:
        SystemExit: If the argument count or configuration is invalid.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        sys.exit(1)

    try:
        config = parse_config(sys.argv[1])
        maze = build_maze(config)

        options = RenderOptions(use_color=supports_color())
        interactive_loop(maze, options=options)
    except (FileNotFoundError, PermissionError, ValueError, MazeError) as e:
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()
