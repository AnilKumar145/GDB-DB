from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enums import Privilege

@dataclass
class Account:
    """Base account class. Subclass for Savings/Current accounts."""
    id: int
    owner: str
    balance: float = 0.0
    currency: str = "USD"
    privilege: Privilege = Privilege.SILVER
    pin: str = ""
    is_active: bool = True
    activated_date: Optional[datetime] = None
    closed_date: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    db_id: Optional[int] = None  # Database primary key (for updates)

    def __post_init__(self):
        if self.activated_date is None:
            self.activated_date = datetime.utcnow()
