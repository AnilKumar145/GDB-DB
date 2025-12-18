from datetime import date
from domain.models import Transaction
from enums import TransactionType
from repository.interfaces import IAccountRepository, ITransactionRepository
from gdb_logging.logger import LoggerProtocol
from exceptions import (
    TransferLimitExceededException,
    AccountNotActiveException,
    InsufficientFundsException,
    TransferFailedException,
)
from utils.validators import AccountValidator


class TransferService:
    """Orchestrates transfers with privilege-based limits and daily tracking.

    Depends on IAccountRepository and ITransactionRepository via constructor injection.
    """

    def __init__(
        self,
        account_repo: IAccountRepository,
        tx_repo: ITransactionRepository,
        logger: LoggerProtocol,
    ) -> None:
        self._accounts = account_repo
        self._tx = tx_repo
        self._logger = logger

    def transfer(self, tx_id: int, from_account_id: int, to_account_id: int, amount: float, pin: str = "") -> Transaction:
        """Transfer funds between accounts.

        Args:
            tx_id: Transaction ID
            from_account_id: Source account
            to_account_id: Destination account
            amount: Amount to transfer
            pin: Account PIN (for validation)

        Returns:
            Transaction record

        Raises:
            TransferLimitExceededException: if limit exceeded
            AccountNotActiveException: if either account inactive
            InsufficientFundsException: if insufficient funds
            TransferFailedException: for other failures
        """
        try:
            # Validate amount
            AccountValidator.validate_positive_amount(amount)

            # Validate: Cannot transfer to same account
            if from_account_id == to_account_id:
                raise TransferFailedException("Cannot transfer funds to the same account")

            # Validate PIN
            AccountValidator.validate_pin_not_empty(pin)
            AccountValidator.validate_pin_format(pin)
            
            # Get both accounts
            from_acc = self._accounts.get(from_account_id)
            to_acc = self._accounts.get(to_account_id)

            if from_acc is None or to_acc is None:
                raise TransferFailedException("Invalid account IDs")

            # Verify PIN of source account
            AccountValidator.validate_pin_match(pin, from_acc.pin)

            # Check both accounts active
            if not from_acc.is_active:
                raise AccountNotActiveException(f"Source account {from_account_id} is inactive")
            if not to_acc.is_active:
                raise AccountNotActiveException(f"Destination account {to_account_id} is inactive")

            # Check sufficient balance
            if from_acc.balance < amount:
                raise InsufficientFundsException(
                    f"Insufficient funds. Balance: {from_acc.balance}, Requested: {amount}"
                )

            # Check privilege-based transfer limit
            limit = from_acc.privilege.limit
            if amount > limit:
                raise TransferLimitExceededException(
                    f"Transfer amount {amount} exceeds privilege limit {limit} for {from_acc.privilege.name}"
                )

            # Check daily transfer total (sum all outgoing transfers today)
            todays_transfers = self._tx.list_for_account_on_date(from_account_id, date.today())
            daily_total = sum(
                t.amount for t in todays_transfers if t.from_account == from_account_id
            )
            daily_allowed = limit  # Or implement a separate daily limit if needed
            if daily_total + amount > daily_allowed:
                raise TransferLimitExceededException(
                    f"Daily transfer limit exceeded. Current: {daily_total}, Requested: {amount}, Limit: {daily_allowed}"
                )

            # Perform transfer
            from_acc.balance -= amount
            to_acc.balance += amount

            # Persist updates
            self._accounts.update(from_acc)
            self._accounts.update(to_acc)

            # Create transaction record
            tx = Transaction(
                id=tx_id,
                date=date.today(),
                from_account=from_account_id,
                to_account=to_account_id,
                amount=amount,
                transaction_type=TransactionType.TRANSFER,
                description="Fund transfer",
            )
            self._tx.add(tx)

            self._logger.info(
                f"Transfer {tx_id}: {from_account_id}->{to_account_id} Amount: {amount}"
            )
            return tx

        except (
            TransferLimitExceededException,
            AccountNotActiveException,
            InsufficientFundsException,
        ):
            raise
        except Exception as e:
            self._logger.error(f"Transfer failed: {e}")
            raise TransferFailedException(str(e))
