from .gdb_exception import GDBException

class DepositFailedException(GDBException):
    """Raised when deposit operation fails."""
    pass
