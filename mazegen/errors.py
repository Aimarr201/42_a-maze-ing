"""Custom exceptions used by the maze project."""


class MazeError(Exception):
    """Base class for every error raised on purpose by this project."""


class DataValidationError(Exception):
    """Excepción personalizada de validacion de datos."""
    def __init__(self, errors: list[str]):
        self.errors = errors

        formatted_message = "Config error:\n" + "\n".join(
            f"{i}. {error}" for i, error in enumerate(errors, start=1)
        )
        super().__init__(formatted_message)


class GenerationError(MazeError):
    """The maze cannot be generated with the given parameters."""
