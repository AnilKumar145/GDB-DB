from dataclasses import dataclass, field
from datetime import datetime
from enums import TransactionType

@dataclass
class TransactionLog:
    """Log entry for audit trail."""
    id: int
    transaction_id: int
    account_id: int
    amount: float
    transaction_type: TransactionType
    timestamp: datetime = field(default_factory=datetime.utcnow)
    details: str = ""
