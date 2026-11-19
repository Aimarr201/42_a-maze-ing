"""Custom exception types used throughout the maze project."""


class MazeError(Exception):
    """Base class for every error raised on purpose by this project."""


class DataValidationError(MazeError):
    """Represent one or more configuration and model validation failures.

    Attributes:
        errors: Individual validation messages collected by a validator.
    """

    def __init__(self, errors: list[str]) -> None:
        """Initialize the error with a list of validation messages.

        Args:
            errors: Validation messages to include in the exception.
        """
        self.errors = errors

        formatted_message = "Config error:\n" + "\n".join(
            f"{i}. {error}" for i, error in enumerate(errors, start=1)
        )
        super().__init__(formatted_message)


class GenerationError(MazeError):
    """Represent a failure to generate or solve a maze with given parameters.

    This exception is raised when generation cannot produce a valid layout
    within the retry limit or when a solver cannot reach the requested exit.
    """
