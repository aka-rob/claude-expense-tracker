"""Data models for expense tracking."""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional
import uuid


class ExpenseCategory:
    """Expense categories for work trips."""
    TRAVEL = "Travel"
    MEALS = "Meals"
    LODGING = "Lodging"
    TRANSPORTATION = "Transportation"
    SUPPLIES = "Supplies"
    OTHER = "Other"

    @classmethod
    def all_categories(cls):
        """Return all available categories."""
        return [cls.TRAVEL, cls.MEALS, cls.LODGING, cls.TRANSPORTATION, cls.SUPPLIES, cls.OTHER]


@dataclass
class Expense:
    """Represents a single expense entry."""

    description: str
    amount: float
    category: str
    date: str
    trip_name: str
    id: str = None
    receipt_path: Optional[str] = None
    notes: Optional[str] = None

    def __post_init__(self):
        """Generate ID if not provided."""
        if self.id is None:
            self.id = str(uuid.uuid4())

    def to_dict(self):
        """Convert expense to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        """Create expense from dictionary."""
        return cls(**data)

    def formatted_amount(self):
        """Return formatted amount string."""
        return f"${self.amount:.2f}"
