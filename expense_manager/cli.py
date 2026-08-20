"""
cli.py
Menu-driven command-line interface for the Personal Expense Manager.
"""

from expense_manager.manager import ExpenseManager, ExpenseManagerError


MENU = """
==================================================
        PERSONAL EXPENSE MANAGER
==================================================
 1. Add a new record (Income / Expense)
 2. View all records
 3. Update a record
 4. Delete a record
 5. Filter / Search records
 6. Sort records
 7. Category-wise expense summary
 8. Monthly summary (income / expense / net)
 9. Overall totals (income, expense, balance)
 0. Exit
==================================================
"""


def print_records(records):
    if not records:
        print("No records found.")
        return
    print("-" * 70)
    for r in records:
        print(r)
    print("-" * 70)
    print(f"Total records: {len(records)}")


def prompt(msg):
    return input(msg).strip()


def add_record_flow(manager):
    print("\n-- Add New Record --")
    date = prompt("Date (YYYY-MM-DD): ")
    category = prompt("Category (e.g. Food, Rent, Salary): ")
    description = prompt("Description: ")
    amount = prompt("Amount: ")
    entry_type = prompt("Type (Income/Expense): ")
    try:
        record = manager.add_record(date, category, description, amount, entry_type)
        print(f"Record added successfully:\n{record}")
    except ExpenseManagerError as e:
        print(f"Error: {e}")


def update_record_flow(manager):
    print("\n-- Update Record --")
    try:
        record_id = int(prompt("Record ID to update: "))
    except ValueError:
        print("Error: Record ID must be a number.")
        return

    print("Leave a field blank to keep it unchanged.")
    date = prompt("New Date (YYYY-MM-DD): ") or None
    category = prompt("New Category: ") or None
    description = prompt("New Description: ") or None
    amount = prompt("New Amount: ") or None
    entry_type = prompt("New Type (Income/Expense): ") or None

    try:
        record = manager.update_record(
            record_id, date=date, category=category,
            description=description, amount=amount, entry_type=entry_type
        )
        print(f"Record updated successfully:\n{record}")
    except ExpenseManagerError as e:
        print(f"Error: {e}")


def delete_record_flow(manager):
    print("\n-- Delete Record --")
    try:
        record_id = int(prompt("Record ID to delete: "))
        record = manager.delete_record(record_id)
        print(f"Deleted:\n{record}")
    except ValueError:
        print("Error: Record ID must be a number.")
    except ExpenseManagerError as e:
        print(f"Error: {e}")


def filter_records_flow(manager):
    print("\n-- Filter / Search Records --")
    category = prompt("Category (blank = any): ") or None
    entry_type = prompt("Type - Income/Expense (blank = any): ") or None
    start_date = prompt("Start date YYYY-MM-DD (blank = any): ") or None
    end_date = prompt("End date YYYY-MM-DD (blank = any): ") or None
    keyword = prompt("Keyword in description (blank = any): ") or None

    try:
        results = manager.filter_records(
            category=category, entry_type=entry_type,
            start_date=start_date, end_date=end_date, keyword=keyword
        )
        print_records(results)
    except ExpenseManagerError as e:
        print(f"Error: {e}")


def sort_records_flow(manager):
    print("\n-- Sort Records --")
    by = prompt("Sort by (date/amount): ").strip().lower() or "date"
    order = prompt("Order (asc/desc): ").strip().lower() or "asc"
    try:
        sorted_records = manager.sort_records(by=by, descending=(order == "desc"))
        print_records(sorted_records)
    except ExpenseManagerError as e:
        print(f"Error: {e}")


def category_summary_flow(manager):
    print("\n-- Category-wise Expense Summary --")
    summary = manager.category_summary()
    if not summary:
        print("No expense records yet.")
        return
    for category, total in summary.items():
        print(f"{category:<20} : {total:>10.2f}")


def monthly_summary_flow(manager):
    print("\n-- Monthly Summary --")
    summary = manager.monthly_summary()
    if not summary:
        print("No records yet.")
        return
    print(f"{'Month':<10}{'Income':>12}{'Expense':>12}{'Net':>12}")
    for month, data in summary.items():
        print(f"{month:<10}{data['income']:>12.2f}{data['expense']:>12.2f}{data['net']:>12.2f}")


def totals_flow(manager):
    print("\n-- Overall Totals --")
    income = manager.total_by_type("Income")
    expense = manager.total_by_type("Expense")
    balance = manager.net_balance()
    print(f"Total Income  : {income:.2f}")
    print(f"Total Expense : {expense:.2f}")
    print(f"Net Balance   : {balance:.2f}")


def run():
    manager = ExpenseManager(storage_path="data/expenses.json")
    actions = {
        "1": lambda: add_record_flow(manager),
        "2": lambda: print_records(manager.records),
        "3": lambda: update_record_flow(manager),
        "4": lambda: delete_record_flow(manager),
        "5": lambda: filter_records_flow(manager),
        "6": lambda: sort_records_flow(manager),
        "7": lambda: category_summary_flow(manager),
        "8": lambda: monthly_summary_flow(manager),
        "9": lambda: totals_flow(manager),
    }

    while True:
        print(MENU)
        choice = prompt("Enter your choice: ")
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice. Please select a valid menu option.")


if __name__ == "__main__":
    run()
