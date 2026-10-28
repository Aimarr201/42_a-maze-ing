"""Custom exceptions used by the maze project."""


class MazeError(Exception):
    """Base class for every error raised on purpose by this project."""


class ConfigError(MazeError):
    """The configuration file is missing, unreadable or invalid."""


class GenerationError(MazeError):
    """The maze cannot be generated with the given parameters."""
