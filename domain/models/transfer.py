from dataclasses import dataclass, field
from datetime import datetime
from enums import TransferMode

@dataclass
class Transfer:
    """Transfer request/context."""
    id: int
    from_account: int
    to_account: int
    amount: float
    mode: TransferMode = TransferMode.SAME_BANK
    pin: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
