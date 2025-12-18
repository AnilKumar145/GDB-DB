"""Validators for business rules."""

from datetime import date, datetime
from typing import List
from domain.models import Account, SavingsAccount, CurrentAccount
from exceptions import ValidationException, AccountCreationException


class AccountValidator:
    """Validates account creation and operations."""

    @staticmethod
    def validate_age_18_plus(dob: date) -> bool:
        """Check if person is 18+ years old.

        Args:
            dob: Date of birth

        Returns:
            True if age >= 18, False otherwise

        Raises:
            ValidationException: if validation fails
        """
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if age < 18:
            raise ValidationException(f"Age must be 18 or older. Current age: {age}")
        return True

    @staticmethod
    def validate_savings_account_unique(
        name: str,
        dob: date,
        existing_accounts: List[Account],
    ) -> None:
        """Validate that Name+DOB combination doesn't exist for Savings accounts.

        Args:
            name: Account holder name
            dob: Date of birth
            existing_accounts: List of existing accounts to check

        Raises:
            AccountCreationException: if duplicate found
        """
        for acc in existing_accounts:
            if isinstance(acc, SavingsAccount):
                if acc.owner == name and acc.date_of_birth == dob:
                    raise AccountCreationException(
                        f"Savings account with name '{name}' and DOB '{dob}' already exists"
                    )

    @staticmethod
    def validate_current_account_unique(
        name: str,
        reg_no: str,
        existing_accounts: List[Account],
    ) -> None:
        """Validate that Name+RegNo combination doesn't exist for Current accounts.

        Args:
            name: Company name
            reg_no: Registration number
            existing_accounts: List of existing accounts to check

        Raises:
            AccountCreationException: if duplicate found or RegNo is null
        """
        if not reg_no or reg_no.strip() == "":
            raise AccountCreationException("Registration number cannot be null or empty")

        for acc in existing_accounts:
            if isinstance(acc, CurrentAccount):
                if acc.owner == name and acc.registration_no == reg_no:
                    raise AccountCreationException(
                        f"Current account with name '{name}' and RegNo '{reg_no}' already exists"
                    )

    @staticmethod
    def validate_account_active(account: Account) -> None:
        """Validate that account is active.

        Args:
            account: Account to check

        Raises:
            ValidationException: if account is not active
        """
        if not account.is_active:
            raise ValidationException(f"Account {account.id} is not active")

    @staticmethod
    def validate_sufficient_balance(account: Account, amount: float) -> None:
        """Validate that account has sufficient balance.

        Args:
            account: Account to check
            amount: Amount to withdraw/transfer

        Raises:
            ValidationException: if insufficient funds
        """
        if account.balance < amount:
            raise ValidationException(
                f"Insufficient funds. Balance: {account.balance}, Requested: {amount}"
            )

    @staticmethod
    def validate_positive_amount(amount: float) -> None:
        """Validate that amount is positive.

        Args:
            amount: Amount to validate

        Raises:
            ValidationException: if amount is not positive
        """
        if amount <= 0:
            raise ValidationException(f"Amount must be positive. Received: {amount}")

    @staticmethod
    def validate_pin_format(pin: str) -> None:
        """Validate that PIN is a 4-digit number.

        Args:
            pin: PIN to validate

        Raises:
            ValidationException: if PIN format is invalid
        """
        if not pin or not pin.isdigit() or len(pin) != 4:
            raise ValidationException("PIN must be exactly 4 digits")

    @staticmethod
    def validate_pin_match(entered_pin: str, stored_pin: str) -> None:
        """Validate that entered PIN matches stored PIN.

        Args:
            entered_pin: PIN provided by user
            stored_pin: PIN stored in account

        Raises:
            ValidationException: if PINs don't match
        """
        if entered_pin != stored_pin:
            raise ValidationException("PIN is incorrect")

    @staticmethod
    def validate_pin_not_empty(pin: str) -> None:
        """Validate that PIN is not empty.

        Args:
            pin: PIN to validate

        Raises:
            ValidationException: if PIN is empty
        """
        if not pin or pin.strip() == "":
            raise ValidationException("PIN cannot be empty")
