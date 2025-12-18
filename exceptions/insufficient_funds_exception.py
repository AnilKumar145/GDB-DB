from .gdb_exception import GDBException

class InsufficientFundsException(GDBException):
    """Raised when account lacks sufficient balance."""
    pass
