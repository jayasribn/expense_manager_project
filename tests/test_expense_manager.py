"""
test_expense_manager.py
Unit tests for the Personal Expense Manager.

Run with: python -m unittest tests/test_expense_manager.py -v
(run from the project root)
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from expense_manager.manager import ExpenseManager, ExpenseManagerError

TEST_STORAGE_PATH = "tests/test_data.json"


class TestExpenseManager(unittest.TestCase):

    def setUp(self):
        # Start each test with a clean, isolated storage file.
        if os.path.exists(TEST_STORAGE_PATH):
            os.remove(TEST_STORAGE_PATH)
        self.manager = ExpenseManager(storage_path=TEST_STORAGE_PATH)

    def tearDown(self):
        if os.path.exists(TEST_STORAGE_PATH):
            os.remove(TEST_STORAGE_PATH)

    # 1. Normal input: adding a valid expense should succeed
    def test_add_valid_expense(self):
        record = self.manager.add_record(
            "2026-08-01", "Food", "Lunch", 180, "Expense"
        )
        self.assertEqual(record.record_id, 1)
        self.assertEqual(record.amount, 180.0)
        self.assertEqual(len(self.manager.records), 1)

    # 2. Invalid input: negative / zero amount must be rejected
    def test_add_invalid_amount_rejected(self):
        with self.assertRaises(ExpenseManagerError):
            self.manager.add_record("2026-08-01", "Food", "Lunch", -50, "Expense")
        with self.assertRaises(ExpenseManagerError):
            self.manager.add_record("2026-08-01", "Food", "Lunch", 0, "Expense")

    # 3. Invalid input: malformed date must be rejected
    def test_add_invalid_date_rejected(self):
        with self.assertRaises(ExpenseManagerError):
            self.manager.add_record("01-08-2026", "Food", "Lunch", 100, "Expense")
        with self.assertRaises(ExpenseManagerError):
            self.manager.add_record("2026-13-40", "Food", "Lunch", 100, "Expense")

    # 4. Boundary / missing-data case: empty description or category rejected
    def test_add_missing_required_field_rejected(self):
        with self.assertRaises(ExpenseManagerError):
            self.manager.add_record("2026-08-01", "", "Lunch", 100, "Expense")
        with self.assertRaises(ExpenseManagerError):
            self.manager.add_record("2026-08-01", "Food", "   ", 100, "Expense")

    # 5. Invalid input: entry type must be Income or Expense only
    def test_invalid_entry_type_rejected(self):
        with self.assertRaises(ExpenseManagerError):
            self.manager.add_record("2026-08-01", "Food", "Lunch", 100, "Investment")

    # 6. Update flow: updating an existing record works correctly
    def test_update_record(self):
        record = self.manager.add_record("2026-08-01", "Food", "Lunch", 100, "Expense")
        updated = self.manager.update_record(record.record_id, amount=250, category="Dining")
        self.assertEqual(updated.amount, 250.0)
        self.assertEqual(updated.category, "Dining")

    # 7. Duplicate-like scenario: two records with identical data are both kept
    # (each gets a unique record_id; the system does not silently merge them)
    def test_duplicate_entries_get_unique_ids(self):
        r1 = self.manager.add_record("2026-08-01", "Food", "Lunch", 180, "Expense")
        r2 = self.manager.add_record("2026-08-01", "Food", "Lunch", 180, "Expense")
        self.assertNotEqual(r1.record_id, r2.record_id)
        self.assertEqual(len(self.manager.records), 2)

    # 8. Delete flow: deleting a non-existent ID raises an error
    def test_delete_nonexistent_record_raises(self):
        with self.assertRaises(ExpenseManagerError):
            self.manager.delete_record(999)

    # 9. Filtering: category and date-range filters return correct subset
    def test_filter_records(self):
        self.manager.add_record("2026-08-01", "Food", "Lunch", 180, "Expense")
        self.manager.add_record("2026-08-05", "Travel", "Bus fare", 40, "Expense")
        self.manager.add_record("2026-08-10", "Salary", "August salary", 40000, "Income")

        food_only = self.manager.filter_records(category="Food")
        self.assertEqual(len(food_only), 1)

        income_only = self.manager.filter_records(entry_type="Income")
        self.assertEqual(len(income_only), 1)

        ranged = self.manager.filter_records(start_date="2026-08-02", end_date="2026-08-06")
        self.assertEqual(len(ranged), 1)
        self.assertEqual(ranged[0].category, "Travel")

    # 10. Reports: totals, net balance, and category summary calculate correctly
    def test_reports_calculate_correctly(self):
        self.manager.add_record("2026-08-01", "Food", "Lunch", 100, "Expense")
        self.manager.add_record("2026-08-02", "Food", "Dinner", 150, "Expense")
        self.manager.add_record("2026-08-03", "Salary", "Pay", 5000, "Income")

        self.assertEqual(self.manager.total_by_type("Expense"), 250.0)
        self.assertEqual(self.manager.total_by_type("Income"), 5000.0)
        self.assertEqual(self.manager.net_balance(), 4750.0)

        category_summary = self.manager.category_summary()
        self.assertEqual(category_summary["Food"], 250.0)

    # 11. Persistence: data survives reload from file (simulates restart)
    def test_persistence_across_reload(self):
        self.manager.add_record("2026-08-01", "Food", "Lunch", 180, "Expense")
        reloaded_manager = ExpenseManager(storage_path=TEST_STORAGE_PATH)
        self.assertEqual(len(reloaded_manager.records), 1)
        self.assertEqual(reloaded_manager.records[0].category, "Food")


if __name__ == "__main__":
    unittest.main()
