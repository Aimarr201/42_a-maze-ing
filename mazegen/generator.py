
from pydantic import BaseModel, model_validator, Field
from typing import Tuple
from pathlib import Path
import os
import sys


class DataValidationError(Exception):
    """Excepción personalizada de validacion de datos."""
    def __init__(self, errors: list[str]):
        self.errors = errors

        formatted_message = "\n".join(
            f"{i}. {error}" for i, error in enumerate(errors, start=1)
        )
        super().__init__(formatted_message)


class Maze(BaseModel):
    width: int
    height: int
    entry: Tuple[int, int]
    exit: Tuple[int, int]
    perfect: bool
    output_file: str = Field(default="maze.txt")

    @model_validator(mode="after")
    def validate_config(self) -> "Maze":
        errors: list[str] = []

        if self.width < 5 or self.width > 50:
            errors.append(f"Width must be between 5 and 50 (got {self.width}).")

        if self.height < 5 or self.height > 50:
            errors.append(f"Height must be between 5 and 50 (got {self.height}).")

        if not (0 <= self.entry[0] < self.width and 0 <= self.entry[1] < self.height):
            errors.append(f"Entry coordinates {self.entry} are out of bounds.")

        if not (0 <= self.exit[0] < self.width and 0 <= self.exit[1] < self.height):
            errors.append(f"Exit coordinates {self.exit} are out of bounds.")

        if self.entry == self.exit:
            errors.append("Entry and exit coordinates cannot be the same.")

        if not self.output_file.endswith('.txt'):
            errors.append("Output file must have a valid extension .txt.")
        else:
            file_path = Path(self.output_file)
            if file_path.exists() and not os.access(file_path, os.W_OK):
                errors.append(f"Output file '{self.output_file}' exists but is not writable.")

        if errors:
            raise DataValidationError(errors)

        return self
