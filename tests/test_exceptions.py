"""Test suite for exception classes."""

import pytest
from exceptions import (
    GDBException,
    ValidationException,
    AccountCreationException,
    DepositFailedException,
    WithdrawalFailedException,
    TransferFailedException,
    InsufficientFundsException,
    UserManagementException,
    AccountException,
)


class TestGDBException:
    """Test base GDBException."""
    
    def test_gdb_exception_creation(self):
        """Test creating GDBException."""
        exc = GDBException("Test error")
        assert str(exc) == "Test error"
    
    def test_gdb_exception_inheritance(self):
        """Test GDBException inherits from Exception."""
        exc = GDBException("Test")
        assert isinstance(exc, Exception)


class TestValidationException:
    """Test ValidationException."""
    
    def test_validation_exception_creation(self):
        """Test creating ValidationException."""
        exc = ValidationException("Invalid input")
        assert str(exc) == "Invalid input"
    
    def test_validation_exception_inheritance(self):
        """Test ValidationException inherits from GDBException."""
        exc = ValidationException("Invalid")
        assert isinstance(exc, GDBException)
    
    def test_validation_exception_with_field(self):
        """Test ValidationException with field information."""
        exc = ValidationException("Age must be >= 18")
        assert "Age" in str(exc)


class TestAccountCreationException:
    """Test AccountCreationException."""
    
    def test_account_creation_exception_creation(self):
        """Test creating AccountCreationException."""
        exc = AccountCreationException("Account creation failed")
        assert str(exc) == "Account creation failed"
    
    def test_account_creation_exception_inheritance(self):
        """Test AccountCreationException inherits from AccountException."""
        exc = AccountCreationException("Failed")
        assert isinstance(exc, (AccountException, GDBException))
    
    def test_account_creation_exception_underage(self):
        """Test underage account creation exception."""
        exc = AccountCreationException("User must be at least 18 years old")
        assert "18" in str(exc)


class TestDepositFailedException:
    """Test DepositFailedException."""
    
    def test_deposit_failed_exception_creation(self):
        """Test creating DepositFailedException."""
        exc = DepositFailedException("Deposit failed")
        assert str(exc) == "Deposit failed"
    
    def test_deposit_failed_exception_inheritance(self):
        """Test DepositFailedException inherits from GDBException."""
        exc = DepositFailedException("Failed")
        assert isinstance(exc, GDBException)
    
    def test_deposit_failed_exception_invalid_amount(self):
        """Test deposit failed with invalid amount."""
        exc = DepositFailedException("Amount must be positive")
        assert "positive" in str(exc).lower()


class TestWithdrawalFailedException:
    """Test WithdrawalFailedException."""
    
    def test_withdrawal_failed_exception_creation(self):
        """Test creating WithdrawalFailedException."""
        exc = WithdrawalFailedException("Withdrawal failed")
        assert str(exc) == "Withdrawal failed"
    
    def test_withdrawal_failed_exception_inheritance(self):
        """Test WithdrawalFailedException inherits from GDBException."""
        exc = WithdrawalFailedException("Failed")
        assert isinstance(exc, GDBException)
    
    def test_withdrawal_failed_exception_invalid_amount(self):
        """Test withdrawal failed with invalid amount."""
        exc = WithdrawalFailedException("Amount cannot be negative")
        assert "negative" in str(exc).lower()


class TestTransferFailedException:
    """Test TransferFailedException."""
    
    def test_transfer_failed_exception_creation(self):
        """Test creating TransferFailedException."""
        exc = TransferFailedException("Transfer failed")
        assert str(exc) == "Transfer failed"
    
    def test_transfer_failed_exception_inheritance(self):
        """Test TransferFailedException inherits from GDBException."""
        exc = TransferFailedException("Failed")
        assert isinstance(exc, GDBException)
    
    def test_transfer_failed_exception_same_account(self):
        """Test transfer to same account."""
        exc = TransferFailedException("Cannot transfer to same account")
        assert "same account" in str(exc).lower()
    
    def test_transfer_failed_exception_privilege_limit(self):
        """Test transfer exceeding privilege limit."""
        exc = TransferFailedException("Transfer limit exceeded for privilege level")
        assert "limit" in str(exc).lower()


class TestInsufficientFundsException:
    """Test InsufficientFundsException."""
    
    def test_insufficient_funds_exception_creation(self):
        """Test creating InsufficientFundsException."""
        exc = InsufficientFundsException("Insufficient funds")
        assert str(exc) == "Insufficient funds"
    
    def test_insufficient_funds_exception_inheritance(self):
        """Test InsufficientFundsException inherits from GDBException."""
        exc = InsufficientFundsException("Insufficient")
        assert isinstance(exc, GDBException)
    
    def test_insufficient_funds_exception_amounts(self):
        """Test exception with amount details."""
        exc = InsufficientFundsException("Balance: 1000, Requested: 5000")
        assert "1000" in str(exc) and "5000" in str(exc)


class TestUserManagementException:
    """Test UserManagementException."""
    
    def test_user_management_exception_creation(self):
        """Test creating UserManagementException."""
        exc = UserManagementException("User management failed")
        assert str(exc) == "User management failed"
    
    def test_user_management_exception_inheritance(self):
        """Test UserManagementException inherits from GDBException."""
        exc = UserManagementException("Failed")
        assert isinstance(exc, GDBException)
    
    def test_user_management_exception_username_exists(self):
        """Test duplicate username exception."""
        exc = UserManagementException("Username already exists")
        assert "already" in str(exc).lower()


class TestAccountException:
    """Test AccountException."""
    
    def test_account_exception_creation(self):
        """Test creating AccountException."""
        exc = AccountException("Account error")
        assert str(exc) == "Account error"
    
    def test_account_exception_inheritance(self):
        """Test AccountException inherits from GDBException."""
        exc = AccountException("Error")
        assert isinstance(exc, GDBException)


class TestExceptionHierarchy:
    """Test exception hierarchy and relationships."""
    
    def test_all_custom_exceptions_inherit_from_gdb_exception(self):
        """Test all exceptions inherit from GDBException."""
        exceptions = [
            ValidationException("test"),
            AccountCreationException("test"),
            DepositFailedException("test"),
            WithdrawalFailedException("test"),
            TransferFailedException("test"),
            InsufficientFundsException("test"),
            UserManagementException("test"),
            AccountException("test"),
        ]
        for exc in exceptions:
            assert isinstance(exc, GDBException)
    
    def test_exceptions_are_python_exceptions(self):
        """Test all exceptions are Python Exceptions."""
        exceptions = [
            ValidationException("test"),
            AccountCreationException("test"),
            DepositFailedException("test"),
            WithdrawalFailedException("test"),
            TransferFailedException("test"),
            InsufficientFundsException("test"),
            UserManagementException("test"),
            AccountException("test"),
            GDBException("test"),
        ]
        for exc in exceptions:
            assert isinstance(exc, Exception)
    
    def test_exception_message_propagation(self):
        """Test exception messages are preserved."""
        message = "Custom error message"
        
        try:
            raise ValidationException(message)
        except ValidationException as e:
            assert str(e) == message
        
        try:
            raise InsufficientFundsException(message)
        except InsufficientFundsException as e:
            assert str(e) == message
    
    def test_catching_base_gdb_exception(self):
        """Test catching all GDB exceptions with base class."""
        exceptions_to_raise = [
            ValidationException("validation"),
            InsufficientFundsException("funds"),
            TransferFailedException("transfer"),
        ]
        
        for exc_to_raise in exceptions_to_raise:
            with pytest.raises(GDBException):
                raise exc_to_raise
    
    def test_exception_with_empty_message(self):
        """Test exception with empty message."""
        exc = GDBException("")
        assert str(exc) == ""
    
    def test_exception_with_multiline_message(self):
        """Test exception with multiline message."""
        message = "Error on line 1\nError on line 2"
        exc = ValidationException(message)
        assert message in str(exc)
