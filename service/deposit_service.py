"""Deposit service for fund deposits."""

from datetime import date
from domain.models import Transaction
from enums import TransactionType
from repository.interfaces import IAccountRepository, ITransactionRepository, ITransactionLogRepository
from gdb_logging.logger import LoggerProtocol
from exceptions import (
    AccountNotActiveException,
    DepositFailedException,
)
from utils.validators import AccountValidator


class DepositService:
    """Handles deposit operations."""

    def __init__(
        self,
        account_repo: IAccountRepository,
        tx_repo: ITransactionRepository,
        log_repo: ITransactionLogRepository,
        logger: LoggerProtocol,
    ) -> None:
        self._accounts = account_repo
        self._tx = tx_repo
        self._logs = log_repo
        self._logger = logger

    def deposit(self, tx_id: int, account_id: int, amount: float, pin: str = "") -> Transaction:
        """Deposit funds into an account.

        Args:
            tx_id: Transaction ID
            account_id: Account to deposit to
            amount: Amount to deposit
            pin: Account PIN for verification

        Returns:
            Transaction record

        Raises:
            AccountNotActiveException: if account is inactive
            DepositFailedException: for other failures
        """
        try:
            # Validate PIN
            AccountValidator.validate_pin_not_empty(pin)
            AccountValidator.validate_pin_format(pin)
            
            # Validate amount
            AccountValidator.validate_positive_amount(amount)

            # Get account
            acc = self._accounts.get(account_id)
            if acc is None:
                raise DepositFailedException(f"Account {account_id} not found")

            # Verify PIN
            AccountValidator.validate_pin_match(pin, acc.pin)

            # Check account active
            if not acc.is_active:
                raise AccountNotActiveException(f"Account {account_id} is inactive")

            # Perform deposit
            acc.balance += amount
            self._accounts.update(acc)

            # Create transaction record
            tx = Transaction(
                id=tx_id,
                date=date.today(),
                from_account=None,
                to_account=account_id,
                amount=amount,
                transaction_type=TransactionType.DEPOSIT,
                description="Deposit via check/cash",
            )
            self._tx.add(tx)

            self._logger.info(f"Deposit {tx_id}: Account {account_id}, Amount: {amount}")
            return tx

        except AccountNotActiveException:
            raise
        except Exception as e:
            self._logger.error(f"Deposit failed: {e}")
            raise DepositFailedException(str(e))
