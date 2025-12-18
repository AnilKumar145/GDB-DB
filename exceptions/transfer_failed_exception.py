from .gdb_exception import GDBException

class TransferFailedException(GDBException):
    """Raised when transfer operation fails."""
    pass

class TransferLimitExceededException(TransferFailedException):
    """Raised when transfer exceeds privilege limit or daily limit."""
    pass
