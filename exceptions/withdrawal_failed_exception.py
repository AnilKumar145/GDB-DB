from .gdb_exception import GDBException

class WithdrawalFailedException(GDBException):
    """Raised when withdrawal operation fails."""
    pass
