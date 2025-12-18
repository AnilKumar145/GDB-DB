from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional
from enums import TransactionType

@dataclass
class Transaction:
    """Represents a transaction (withdrawal, deposit, or transfer)."""
    id: int
    date: date
    from_account: Optional[int]
    to_account: Optional[int]
    amount: float
    transaction_type: TransactionType = TransactionType.TRANSFER
    description: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
