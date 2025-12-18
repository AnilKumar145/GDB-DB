from typing import Protocol
from datetime import datetime
from domain.models import Account, SavingsAccount, CurrentAccount
from repository.interfaces import IAccountRepository
from gdb_logging.logger import LoggerProtocol
from exceptions import AccountCreationException, AccountNotActiveException
from utils.validators import AccountValidator


class AccountManager:
    """Manages account lifecycle using only IAccountRepository.

    Constructor-injected dependencies: repository, logger
    """

    def __init__(self, repo: IAccountRepository, logger: LoggerProtocol) -> None:
        self._repo = repo
        self._logger = logger

    def create_savings_account(self, account: SavingsAccount) -> None:
        """Create a savings account with validation.

        Args:
            account: SavingsAccount object

        Raises:
            AccountCreationException: if validation fails
        """
        try:
            # Validate age
            if account.date_of_birth:
                AccountValidator.validate_age_18_plus(account.date_of_birth)

            # Validate uniqueness (Name + DOB)
            existing = self._repo.list_all()
            if account.date_of_birth:
                AccountValidator.validate_savings_account_unique(
                    account.owner, account.date_of_birth, existing
                )

            # Ensure account is active
            account.is_active = True
            account.activated_date = datetime.utcnow()

            self._repo.add(account)
            self._logger.info(
                f"Savings account created: {account.id} owner={account.owner} "
                f"privilege={account.privilege.name}"
            )
        except Exception as e:
            self._logger.error(f"Savings account creation failed: {e}")
            raise AccountCreationException(str(e))

    def create_current_account(self, account: CurrentAccount) -> None:
        """Create a current account with validation.

        Args:
            account: CurrentAccount object

        Raises:
            AccountCreationException: if validation fails
        """
        try:
            # Validate registration number not null
            AccountValidator.validate_current_account_unique(
                account.owner, account.registration_no, self._repo.list_all()
            )

            # Ensure account is active
            account.is_active = True
            account.activated_date = datetime.utcnow()

            self._repo.add(account)
            self._logger.info(
                f"Current account created: {account.id} owner={account.owner} "
                f"privilege={account.privilege.name}"
            )
        except Exception as e:
            self._logger.error(f"Current account creation failed: {e}")
            raise AccountCreationException(str(e))

    def get_account(self, account_id: int) -> Account:
        """Get account by ID.

        Args:
            account_id: Account ID

        Returns:
            Account object

        Raises:
            KeyError: if account not found
        """
        acc = self._repo.get(account_id)
        if acc is None:
            self._logger.warning(f"Account not found: {account_id}")
            raise KeyError("Account not found")
        return acc

    def close_account(self, account_id: int) -> None:
        """Close an account.

        Args:
            account_id: Account ID to close

        Raises:
            AccountNotActiveException: if account already closed
        """
        acc = self._repo.get(account_id)
        if acc is None:
            raise KeyError("Account not found")

        if not acc.is_active:
            raise AccountNotActiveException(f"Account {account_id} is already closed")

        acc.is_active = False
        acc.closed_date = datetime.utcnow()
        self._repo.update(acc)

        self._logger.info(f"Account closed: {account_id}")

    def activate_account(self, account_id: int) -> None:
        """Activate an inactive account.

        Args:
            account_id: Account ID to activate
        """
        acc = self._repo.get(account_id)
        if acc is None:
            raise KeyError("Account not found")

        acc.is_active = True
        if not acc.activated_date:
            acc.activated_date = datetime.utcnow()
        self._repo.update(acc)

        self._logger.info(f"Account activated: {account_id}")

    def list_accounts_by_owner(self, owner: str):
        """List all accounts for an owner.

        Args:
            owner: Username of owner

        Returns:
            List of Account objects
        """
        return self._repo.list_by_owner(owner)
