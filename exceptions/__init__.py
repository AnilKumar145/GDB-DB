"""Custom exceptions for GDB prototype."""


class GDBException(Exception):
    """Base exception for all GDB errors."""
    pass


class AccountException(GDBException):
    """Base exception for account operations."""
    pass


class AccountNotActiveException(AccountException):
    """Raised when operation attempted on inactive account."""
    pass


class AccountCreationException(AccountException):
    """Raised when account creation fails."""
    pass


class InsufficientFundsException(GDBException):
    """Raised when account lacks sufficient balance."""
    pass


class WithdrawalFailedException(GDBException):
    """Raised when withdrawal operation fails."""
    pass


class DepositFailedException(GDBException):
    """Raised when deposit operation fails."""
    pass


class TransferFailedException(GDBException):
    """Raised when transfer operation fails."""
    pass


class TransferLimitExceededException(TransferFailedException):
    """Raised when transfer exceeds privilege limit or daily limit."""
    pass


class UserManagementException(GDBException):
    """Raised for user operation failures."""
    pass


class ValidationException(GDBException):
    """Raised for validation failures."""
    pass
