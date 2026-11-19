"""Test suite for configuration parsing and application input validation.

These tests cover complete and partial configuration files, malformed lines,
file-system errors, required fields, coordinates, dimensions, output paths,
Pydantic model validation, command arguments, deterministic generation, and
seed behavior.  The tests use temporary directories wherever files are needed
so they do not modify real project output files.
"""

import builtins
import importlib.util
from pathlib import Path
import sys

import pytest
from pydantic import ValidationError

from mazegen.errors import DataValidationError
from mazegen.generator import generate
from mazegen.maze import ALL_WALLS, Maze

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

APP_MODULE_PATH = PROJECT_ROOT / "a_maze_ing.py"
APP_SPEC = importlib.util.spec_from_file_location(
    "a_maze_ing", APP_MODULE_PATH
)
if APP_SPEC is None or APP_SPEC.loader is None:
    raise ImportError(f"Cannot load application module from {APP_MODULE_PATH}")
APP_MODULE = importlib.util.module_from_spec(APP_SPEC)
APP_SPEC.loader.exec_module(APP_MODULE)

build_maze = APP_MODULE.build_maze
main = APP_MODULE.main
parse_config = APP_MODULE.parse_config


VALID_CONFIG = {
    "WIDTH": "20",
    "HEIGHT": "15",
    "ENTRY": "1,1",
    "EXIT": "19,14",
    "PERFECT": "True",
    "OUTPUT_FILE": "maze.txt",
}


def write_config(path: Path, content: str) -> Path:
    """Write a configuration fixture and return its path."""
    path.write_text(content, encoding="utf-8")
    return path


def test_parse_config_reads_the_complete_config(tmp_path: Path) -> None:
    """Test parsing every supported configuration field."""
    path = write_config(
        tmp_path / "config.txt",
        """
        WIDTH=20
        HEIGHT=15
        ENTRY=1,1
        EXIT=19,14
        PERFECT=True
        OUTPUT_FILE=maze.txt
        """,
    )

    assert parse_config(str(path)) == VALID_CONFIG


def test_parse_config_ignores_blank_lines(tmp_path: Path) -> None:
    """Test that blank lines and surrounding whitespace are ignored."""
    path = write_config(
        tmp_path / "config.txt",
        """
        WIDTH = 20
        HEIGHT=15
        """,
    )

    assert parse_config(str(path)) == {"WIDTH": "20", "HEIGHT": "15"}


def test_parse_config_normalizes_keys_to_uppercase(tmp_path: Path) -> None:
    """Test normalization of configuration keys to uppercase."""
    path = write_config(tmp_path / "config.txt", "width = 20\nHeight=15\n")

    assert parse_config(str(path)) == {"WIDTH": "20", "HEIGHT": "15"}


def test_parse_config_keeps_values_after_equals(tmp_path: Path) -> None:
    """Test that equals signs after the first one remain in the value."""
    path = write_config(
        tmp_path / "config.txt",
        "OUTPUT_FILE=maze=backup.txt\n",
    )

    assert parse_config(str(path))["OUTPUT_FILE"] == "maze=backup.txt"


def test_parse_config_last_duplicate_key_wins(tmp_path: Path) -> None:
    """Test that the final duplicate key replaces earlier values."""
    path = write_config(tmp_path / "config.txt", "WIDTH=20\nWIDTH=30\n")

    assert parse_config(str(path))["WIDTH"] == "30"


def test_parse_config_rejects_a_line_without_equals(tmp_path: Path) -> None:
    """Test rejection of malformed configuration lines."""
    path = write_config(tmp_path / "config.txt", "WIDTH 20\n")

    with pytest.raises(ValueError, match="line 1"):
        parse_config(str(path))


def test_parse_config_rejects_empty_key(tmp_path: Path) -> None:
    """Test rejection of a line whose key is empty (e.g. '=value')."""
    path = write_config(tmp_path / "config.txt", "=some_value\n")

    with pytest.raises(ValueError, match="Empty key"):
        parse_config(str(path))


def test_parse_config_reports_the_real_line_number_after_comments(
    tmp_path: Path,
) -> None:
    """Test line-number reporting when an earlier blank line exists."""
    path = write_config(tmp_path / "config.txt", "\n\nBROKEN\n")

    with pytest.raises(ValueError, match="line 3"):
        parse_config(str(path))


def test_parse_config_raises_for_a_missing_file(tmp_path: Path) -> None:
    """Test that a missing configuration file raises a readable error."""
    path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError, match="not found"):
        parse_config(str(path))


def test_parse_config_translates_permission_errors(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Test translation of file permission errors."""
    path = tmp_path / "config.txt"
    path.write_text("WIDTH=20\n", encoding="utf-8")
    original_open = builtins.open

    def permission_denied(*args: object, **kwargs: object) -> object:
        """Raise a permission error for the simulated file operation."""
        raise PermissionError("permission denied")

    monkeypatch.setattr(builtins, "open", permission_denied)

    with pytest.raises(PermissionError, match="Permission denied reading"):
        parse_config(str(path))

    monkeypatch.setattr(builtins, "open", original_open)


def test_build_maze_creates_a_maze_from_string_values(tmp_path: Path) -> None:
    """Test construction of a Maze from string configuration values."""
    config = {**VALID_CONFIG, "OUTPUT_FILE": str(tmp_path / "maze.txt")}

    maze = build_maze(config)

    assert isinstance(maze, Maze)
    assert maze.width == 20
    assert maze.height == 15
    assert maze.entry == (1, 1)
    assert maze.exit == (19, 14)
    assert maze.perfect is True
    assert maze.cells == [[ALL_WALLS] * 20 for _ in range(15)]


@pytest.mark.parametrize("value", ["true", "TRUE", "1", "yes", "YeS"])
def test_build_maze_accepts_true_values(value: str) -> None:
    """Test all supported true values for the perfect setting."""
    config = {**VALID_CONFIG, "PERFECT": value}

    assert build_maze(config).perfect is True


@pytest.mark.parametrize("value", ["false", "FALSE", "0", "no"])
def test_build_maze_treats_false_perfect_values_as_false(value: str) -> None:
    """Test recognized false values for the perfect setting."""
    config = {**VALID_CONFIG, "PERFECT": value}

    assert build_maze(config).perfect is False


@pytest.mark.parametrize("value", ["anything", "Trsue", "fals", "oui"])
def test_build_maze_rejects_unrecognized_perfect_values(
    value: str,
) -> None:
    """Test that unrecognized values for PERFECT are rejected."""
    config = {**VALID_CONFIG, "PERFECT": value}

    with pytest.raises(DataValidationError, match="boolean value"):
        build_maze(config)


def test_build_maze_rejects_empty_perfect_value_as_required() -> None:
    """Test that an empty PERFECT value is treated as missing/required."""
    config = {**VALID_CONFIG, "PERFECT": ""}

    with pytest.raises(DataValidationError, match="Perfect is required"):
        build_maze(config)


def test_build_maze_rejects_all_missing_required_fields() -> None:
    """Test reporting of every missing required field."""
    with pytest.raises(DataValidationError) as error:
        build_maze({})

    assert len(error.value.errors) == 6
    assert "Width is required" in str(error.value)
    assert "Perfect is required" in str(error.value)
    assert "Output file is required" in str(error.value)


@pytest.mark.parametrize(
    "field",
    ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "PERFECT", "OUTPUT_FILE"],
)
def test_build_maze_rejects_blank_required_fields(field: str) -> None:
    """Test rejection of blank required configuration fields."""
    config = {**VALID_CONFIG, field: "   "}

    with pytest.raises(DataValidationError, match="is required"):
        build_maze(config)


@pytest.mark.parametrize("field", ["WIDTH", "HEIGHT"])
def test_build_maze_rejects_non_integer_dimensions(field: str) -> None:
    """Test rejection of non-integer maze dimensions."""
    config = {**VALID_CONFIG, field: "not-an-integer"}

    with pytest.raises(ValueError):
        build_maze(config)


def test_build_maze_rejects_missing_perfect_key() -> None:
    """Test that a missing PERFECT key is rejected as a required field."""
    config = {k: v for k, v in VALID_CONFIG.items() if k != "PERFECT"}

    with pytest.raises(DataValidationError, match="Perfect is required"):
        build_maze(config)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("ENTRY", "1"),
        ("ENTRY", "1,1,1"),
        ("ENTRY", "a,1"),
        ("EXIT", "19"),
        ("EXIT", "19,14,1"),
        ("EXIT", "19,b"),
    ],
)
def test_build_maze_rejects_malformed_coordinates(
    field: str, value: str
) -> None:
    """Test rejection of malformed entry and exit coordinate values."""
    config = {**VALID_CONFIG, field: value}

    with pytest.raises((ValueError, IndexError)):
        build_maze(config)


@pytest.mark.parametrize(
    ("width", "height"),
    [(4, 15), (51, 15), (20, 4), (20, 51)],
)
def test_maze_rejects_dimensions_outside_the_allowed_range(
    width: int, height: int
) -> None:
    """Test rejection of maze dimensions outside the allowed range."""
    config = {
        **VALID_CONFIG,
        "WIDTH": str(width),
        "HEIGHT": str(height),
    }

    with pytest.raises(DataValidationError, match="between 5 and 50"):
        build_maze(config)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("ENTRY", "-1,1", "Entry coordinates"),
        ("ENTRY", "20,1", "Entry coordinates"),
        ("ENTRY", "1,15", "Entry coordinates"),
        ("EXIT", "-1,1", "Exit coordinates"),
        ("EXIT", "20,1", "Exit coordinates"),
        ("EXIT", "1,15", "Exit coordinates"),
    ],
)
def test_build_maze_rejects_coordinates_outside_the_grid(
    field: str, value: str, message: str
) -> None:
    """Test rejection of entry and exit coordinates outside the grid."""
    config = {**VALID_CONFIG, field: value}

    with pytest.raises(DataValidationError, match=message):
        build_maze(config)


def test_build_maze_rejects_equal_entry_and_exit() -> None:
    """Test rejection of identical entry and exit coordinates."""
    config = {**VALID_CONFIG, "ENTRY": "1,1", "EXIT": "1,1"}

    with pytest.raises(
        DataValidationError,
        match="Entry and exit coordinates cannot be the same",
    ):
        build_maze(config)


@pytest.mark.parametrize("filename", ["maze", "maze.csv", "maze.txt.bak"])
def test_build_maze_rejects_output_files_without_txt_extension(
    filename: str,
) -> None:
    """Test rejection of output filenames without a txt extension."""
    config = {**VALID_CONFIG, "OUTPUT_FILE": filename}

    with pytest.raises(DataValidationError, match="valid extension"):
        build_maze(config)


def test_build_maze_rejects_an_empty_output_filename() -> None:
    """Test rejection of an empty output filename."""
    config = {**VALID_CONFIG, "OUTPUT_FILE": ""}

    with pytest.raises(DataValidationError, match="Output file is required"):
        build_maze(config)


def test_build_maze_rejects_an_existing_non_writable_output_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Test rejection of existing output files without write access."""
    output = tmp_path / "maze.txt"
    output.write_text("", encoding="utf-8")

    def report_not_writable(path: str, mode: int) -> bool:
        """Report that the simulated output file is not writable."""
        return False

    monkeypatch.setattr("mazegen.maze.os.access", report_not_writable)

    config = {**VALID_CONFIG, "OUTPUT_FILE": str(output)}

    with pytest.raises(DataValidationError, match="not writable"):
        build_maze(config)


def test_build_maze_rejects_output_path_that_is_a_directory(
    tmp_path: Path,
) -> None:
    """Test rejection when output path points to an existing directory."""
    dir_path = tmp_path / "folder.txt"
    dir_path.mkdir()

    config = {**VALID_CONFIG, "OUTPUT_FILE": str(dir_path)}

    with pytest.raises(DataValidationError, match="directory"):
        build_maze(config)


@pytest.mark.parametrize(
    "filename",
    [
        "../maze.txt",
        "../../maze.txt",
        "folder/../maze.txt",
        "folder/../../maze.txt",
        "./../maze.txt",
    ],
)
def test_build_maze_rejects_parent_traversal_in_output_paths(
    filename: str,
) -> None:
    """Test rejection of output paths containing parent traversal."""
    config = {**VALID_CONFIG, "OUTPUT_FILE": filename}

    with pytest.raises(
        DataValidationError, match="parent|traversal|relative|path"
    ):
        build_maze(config)


def test_maze_initializes_every_cell_with_all_walls(tmp_path: Path) -> None:
    """Test initialization of every maze cell with all walls closed."""
    maze = Maze(
        width=5,
        height=6,
        entry=(0, 0),
        exit=(4, 5),
        perfect=False,
        output_file=str(tmp_path / "maze.txt"),
    )

    assert len(maze.cells) == 6
    assert all(len(row) == 5 for row in maze.cells)
    assert all(cell == ALL_WALLS for row in maze.cells for cell in row)


def test_maze_rejects_missing_required_model_fields() -> None:
    """Test rejection of Maze models missing required fields."""
    with pytest.raises(ValidationError):
        Maze.model_validate(
            {
                "width": 5,
                "height": 5,
                "entry": (0, 0),
                "exit": (4, 4),
                "perfect": True,
            }
        )


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["a_maze_ing.py"], "Usage: python3 a_maze_ing.py <config_file>"),
        (["a_maze_ing.py", "one.txt", "two.txt"], "Usage:"),
    ],
)
def test_main_requires_exactly_one_config_argument(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
    expected: str,
) -> None:
    """Test that main requires exactly one configuration argument."""
    monkeypatch.setattr(sys, "argv", argv)

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 1
    assert expected in capsys.readouterr().out


def test_main_reports_a_missing_config_file(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    """Test user-visible reporting of a missing configuration file."""
    monkeypatch.setattr(
        sys, "argv", ["a_maze_ing.py", str(tmp_path / "no.txt")]
    )

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 1
    assert "not found" in capsys.readouterr().out


def test_generate_is_reproducible_with_the_same_seed() -> None:
    """Test reproducible maze generation for identical seeds."""
    maze_a = Maze(
        width=11,
        height=11,
        entry=(0, 0),
        exit=(10, 10),
        output_file="maze.txt",
        seed=424242,
        perfect=False,
    )
    maze_b = Maze(
        width=11,
        height=11,
        entry=(0, 0),
        exit=(10, 10),
        output_file="maze.txt",
        seed=424242,
        perfect=False,
    )

    generate(maze_a, loop_ratio=0.3)
    generate(maze_b, loop_ratio=0.3)

    assert maze_a.cells == maze_b.cells


def test_generate_changes_when_seed_changes() -> None:
    """Test that different seeds produce different mazes."""
    maze_a = Maze(
        width=11,
        height=11,
        entry=(0, 0),
        exit=(10, 10),
        output_file="maze.txt",
        seed=12345,
        perfect=False,
    )
    maze_b = Maze(
        width=11,
        height=11,
        entry=(0, 0),
        exit=(10, 10),
        output_file="maze.txt",
        seed=54321,
        perfect=False,
    )

    generate(maze_a, loop_ratio=0.3)
    generate(maze_b, loop_ratio=0.3)

    assert maze_a.cells != maze_b.cells
