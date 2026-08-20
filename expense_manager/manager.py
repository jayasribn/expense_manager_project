"""
manager.py
Contains the ExpenseManager class: the core engine of the application.
Handles CRUD operations, JSON persistence, filtering, searching, sorting,
and summary/report generation.
"""

import json
import os
from collections import defaultdict

from expense_manager.models import Expense


class ExpenseManagerError(Exception):
    """Custom exception for expense-manager-specific errors."""
    pass


class ExpenseManager:
    """
    Manages a collection of Expense records, including persistence to a
    JSON file on disk.
    """

    def __init__(self, storage_path="data/expenses.json"):
        self.storage_path = storage_path
        self.records = []          # list of Expense objects
        self._next_id = 1
        self.load_from_file()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def load_from_file(self):
        """Load records from the JSON file. Starts empty if file is missing/corrupt."""
        if not os.path.exists(self.storage_path):
            self.records = []
            self._next_id = 1
            return

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
            self.records = [Expense.from_dict(item) for item in raw_data]
            self._next_id = (
                max((r.record_id for r in self.records), default=0) + 1
            )
        except (json.JSONDecodeError, OSError) as exc:
            # If the file is corrupted or unreadable, fail safe with an empty ledger
            # rather than crashing the whole application.
            print(f"Warning: could not read existing data file ({exc}). "
                  f"Starting with an empty ledger.")
            self.records = []
            self._next_id = 1

    def save_to_file(self):
        """Persist the current in-memory records to the JSON file."""
        os.makedirs(os.path.dirname(self.storage_path) or ".", exist_ok=True)
        try:
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump([r.to_dict() for r in self.records], f, indent=2)
        except OSError as exc:
            raise ExpenseManagerError(f"Failed to save data: {exc}") from exc

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _validate_amount(amount):
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ExpenseManagerError("Amount must be a valid number.")
        if amount <= 0:
            raise ExpenseManagerError("Amount must be greater than zero.")
        return round(amount, 2)

    @staticmethod
    def _validate_date(date_str):
        if not Expense.is_valid_date(date_str):
            raise ExpenseManagerError("Date must be in YYYY-MM-DD format and a real date.")
        return date_str

    @staticmethod
    def _validate_type(entry_type):
        entry_type = entry_type.strip().capitalize()
        if entry_type not in Expense.VALID_TYPES:
            raise ExpenseManagerError("Type must be either 'Income' or 'Expense'.")
        return entry_type

    @staticmethod
    def _validate_text(value, field_name):
        if not value or not str(value).strip():
            raise ExpenseManagerError(f"{field_name} cannot be empty.")
        return str(value).strip()

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------
    def add_record(self, date, category, description, amount, entry_type):
        """Validate inputs and add a new record. Returns the created Expense."""
        date = self._validate_date(date)
        category = self._validate_text(category, "Category")
        description = self._validate_text(description, "Description")
        amount = self._validate_amount(amount)
        entry_type = self._validate_type(entry_type)

        record = Expense(self._next_id, date, category, description, amount, entry_type)
        self.records.append(record)
        self._next_id += 1
        self.save_to_file()
        return record

    def get_record(self, record_id):
        for r in self.records:
            if r.record_id == record_id:
                return r
        raise ExpenseManagerError(f"No record found with ID {record_id}.")

    def update_record(self, record_id, **fields):
        """
        Update one or more fields of an existing record.
        Accepted keyword fields: date, category, description, amount, entry_type.
        """
        record = self.get_record(record_id)

        if "date" in fields and fields["date"] is not None:
            record.date = self._validate_date(fields["date"])
        if "category" in fields and fields["category"] is not None:
            record.category = self._validate_text(fields["category"], "Category")
        if "description" in fields and fields["description"] is not None:
            record.description = self._validate_text(fields["description"], "Description")
        if "amount" in fields and fields["amount"] is not None:
            record.amount = self._validate_amount(fields["amount"])
        if "entry_type" in fields and fields["entry_type"] is not None:
            record.entry_type = self._validate_type(fields["entry_type"])

        self.save_to_file()
        return record

    def delete_record(self, record_id):
        record = self.get_record(record_id)
        self.records.remove(record)
        self.save_to_file()
        return record

    # ------------------------------------------------------------------
    # Search / filter / sort
    # ------------------------------------------------------------------
    def filter_records(self, category=None, entry_type=None,
                        start_date=None, end_date=None, keyword=None):
        """Return records matching all given (optional) filter criteria."""
        results = self.records

        if category:
            results = [r for r in results if r.category.lower() == category.lower()]
        if entry_type:
            entry_type = entry_type.capitalize()
            results = [r for r in results if r.entry_type == entry_type]
        if start_date:
            self._validate_date(start_date)
            results = [r for r in results if r.date >= start_date]
        if end_date:
            self._validate_date(end_date)
            results = [r for r in results if r.date <= end_date]
        if keyword:
            keyword = keyword.lower()
            results = [r for r in results if keyword in r.description.lower()]

        return results

    def sort_records(self, records=None, by="date", descending=False):
        """Sort a list of records by 'date' or 'amount'."""
        records = self.records if records is None else records
        if by not in ("date", "amount"):
            raise ExpenseManagerError("Can only sort by 'date' or 'amount'.")
        return sorted(records, key=lambda r: getattr(r, by), reverse=descending)

    # ------------------------------------------------------------------
    # Reports / summaries
    # ------------------------------------------------------------------
    def total_by_type(self, entry_type):
        entry_type = entry_type.capitalize()
        return round(sum(r.amount for r in self.records if r.entry_type == entry_type), 2)

    def net_balance(self):
        return round(self.total_by_type("Income") - self.total_by_type("Expense"), 2)

    def category_summary(self):
        """Return a dict of {category: total_expense_amount} for Expense-type records."""
        summary = defaultdict(float)
        for r in self.records:
            if r.entry_type == "Expense":
                summary[r.category] += r.amount
        return {k: round(v, 2) for k, v in sorted(summary.items(), key=lambda x: -x[1])}

    def monthly_summary(self):
        """Return a dict of {'YYYY-MM': {'income': x, 'expense': y, 'net': z}}."""
        summary = defaultdict(lambda: {"income": 0.0, "expense": 0.0})
        for r in self.records:
            month_key = r.date[:7]  # YYYY-MM
            if r.entry_type == "Income":
                summary[month_key]["income"] += r.amount
            else:
                summary[month_key]["expense"] += r.amount

        result = {}
        for month in sorted(summary.keys()):
            income = round(summary[month]["income"], 2)
            expense = round(summary[month]["expense"], 2)
            result[month] = {
                "income": income,
                "expense": expense,
                "net": round(income - expense, 2),
            }
        return result
