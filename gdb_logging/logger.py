from typing import List, Protocol


class LoggerProtocol(Protocol):
    """A minimal logger protocol used for dependency injection."""

    def info(self, msg: str) -> None: ...

    def warning(self, msg: str) -> None: ...

    def error(self, msg: str) -> None: ...


class InMemoryLogger:
    """A logger that stores logs in-memory list for tests and inspection.

    Implements a subset of the stdlib Logger interface (info, warning, error).
    """

    def __init__(self) -> None:
        self.records: List[str] = []

    def info(self, msg: str) -> None:
        self.records.append(f"INFO: {msg}")

    def warning(self, msg: str) -> None:
        self.records.append(f"WARN: {msg}")

    def error(self, msg: str) -> None:
        self.records.append(f"ERR: {msg}")
