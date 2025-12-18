from .gdb_exception import GDBException

class ValidationException(GDBException):
    """Raised for validation failures."""
    pass
