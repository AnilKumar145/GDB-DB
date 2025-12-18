from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from datetime import date
from domain.models import Account, Transaction, User, TransactionLog


class IAccountRepository(ABC):
    """Interface for account persistence."""

    @abstractmethod
    def add(self, account: Account) -> None:
        pass

    @abstractmethod
    def get(self, account_id: int) -> Optional[Account]:
        pass

    @abstractmethod
    def update(self, account: Account) -> None:
        pass

    @abstractmethod
    def list_by_owner(self, owner: str) -> List[Account]:
        pass

    @abstractmethod
    def list_all(self) -> List[Account]:
        pass


class ITransactionRepository(ABC):
    """Interface for transaction persistence grouped by date."""

    @abstractmethod
    def add(self, transaction: Transaction) -> None:
        pass

    @abstractmethod
    def list_by_date(self, d: date) -> List[Transaction]:
        pass

    @abstractmethod
    def list_for_account_on_date(self, account_id: int, d: date) -> List[Transaction]:
        pass

    @abstractmethod
    def list_for_account(self, account_id: int) -> List[Transaction]:
        pass


class ITransactionLogRepository(ABC):
    """Interface for transaction log persistence (audit trail)."""

    @abstractmethod
    def add(self, log: TransactionLog) -> None:
        pass

    @abstractmethod
    def list_by_date(self, d: date) -> List[TransactionLog]:
        pass

    @abstractmethod
    def list_by_account_id(self, account_id: int) -> List[TransactionLog]:
        pass

    @abstractmethod
    def list_all(self) -> List[TransactionLog]:
        pass


class IUserRepository(ABC):
    """Interface for user persistence keyed by username."""

    @abstractmethod
    def add(self, user: User) -> None:
        pass

    @abstractmethod
    def get(self, username: str) -> Optional[User]:
        pass

    @abstractmethod
    def update(self, user: User) -> None:
        pass

    @abstractmethod
    def list_all(self) -> List[User]:
        pass
