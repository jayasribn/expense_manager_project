"""
models.py
Defines the Expense data model used throughout the application.
"""

from datetime import datetime


class Expense:
    """
    Represents a single financial record (an Income or an Expense entry).

    Attributes:
        record_id (int): Unique identifier for the record.
        date (str): Date of the transaction in YYYY-MM-DD format.
        category (str): Category of the transaction (e.g. Food, Rent, Salary).
        description (str): Short free-text description.
        amount (float): Transaction amount (always stored as a positive number).
        entry_type (str): Either "Income" or "Expense".
    """

    VALID_TYPES = ("Income", "Expense")

    def __init__(self, record_id, date, category, description, amount, entry_type):
        self.record_id = record_id
        self.date = date
        self.category = category
        self.description = description
        self.amount = amount
        self.entry_type = entry_type

    def to_dict(self):
        """Convert this Expense object into a plain dictionary for JSON storage."""
        return {
            "record_id": self.record_id,
            "date": self.date,
            "category": self.category,
            "description": self.description,
            "amount": self.amount,
            "entry_type": self.entry_type,
        }

    @staticmethod
    def from_dict(data):
        """Build an Expense object back from a dictionary (used when loading JSON)."""
        return Expense(
            record_id=data["record_id"],
            date=data["date"],
            category=data["category"],
            description=data["description"],
            amount=data["amount"],
            entry_type=data["entry_type"],
        )

    @staticmethod
    def is_valid_date(date_str):
        """Return True if date_str matches YYYY-MM-DD and is a real calendar date."""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except (ValueError, TypeError):
            return False

    def __str__(self):
        sign = "+" if self.entry_type == "Income" else "-"
        return (
            f"[{self.record_id:03d}] {self.date} | {self.entry_type:<7} | "
            f"{self.category:<15} | {sign}{self.amount:>10.2f} | {self.description}"
        )
