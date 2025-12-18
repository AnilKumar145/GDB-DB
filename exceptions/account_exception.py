from .gdb_exception import GDBException

class AccountException(GDBException):
    """Base exception for account operations."""
    pass

class AccountNotActiveException(AccountException):
    """Raised when operation attempted on inactive account."""
    pass

class AccountCreationException(AccountException):
    """Raised when account creation fails."""
    pass
