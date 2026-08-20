# Personal Expense Manager

A menu-driven, terminal-based Python application to record, track, and
analyze personal income and expenses, built as the Track 1 Level-4 project
for the Learn Depth Machine Learning Internship (100-Project Challenge
Library, Project #2).

## Problem Statement

Manage expenses with CRUD operations, categories, filters, summaries, and
persistent storage.

## Objective

Build a functional Python application that lets a user record daily income
and expense transactions, organize them by category, search/filter/sort
them, and generate summary reports — all while validating input and
persisting data between runs.

## Features

- **Add** a new Income or Expense record (date, category, description, amount)
- **View** all records in a clean tabular format
- **Update** any field of an existing record by its ID
- **Delete** a record by its ID
- **Filter / Search** records by category, type, date range, or keyword in description
- **Sort** records by date or amount (ascending/descending)
- **Category-wise summary** — total spend per category
- **Monthly summary** — income, expense, and net balance per month
- **Overall totals** — total income, total expense, net balance
- **Input validation** on every field (date format, positive numeric amount, valid type, non-empty text)
- **Exception handling** for invalid input and file I/O errors
- **Persistent storage** — all data is saved to `data/expenses.json` and reloaded automatically on the next run

## Technologies Used

- Python 3 (standard library only — no external dependencies for the app itself)
- `json` module for persistent storage
- `unittest` for automated testing
- `datetime` for date validation

## Project Structure

```
expense_manager_project/
├── main.py                        # Entry point — run this file
├── expense_manager/
│   ├── __init__.py
│   ├── models.py                  # Expense data model (OOP)
│   ├── manager.py                 # ExpenseManager: CRUD, persistence, reports
│   └── cli.py                     # Menu-driven command-line interface
├── tests/
│   └── test_expense_manager.py    # 11 automated unit tests
├── data/
│   └── expenses.json              # Auto-created persistent data file
├── screenshots/                   # Demo evidence
└── README.md
```

## Installation / Setup

No installation needed beyond Python 3 (3.8+ recommended). No third-party
packages are required to run the application.

```bash
# Clone or copy the project folder, then:
cd expense_manager_project
```

## How to Run

```bash
python main.py
```

You'll see a numbered menu. Enter the number corresponding to the action
you want (add, view, update, delete, filter, sort, summaries, totals, or
exit). All changes are saved automatically to `data/expenses.json`.

## How to Run Tests

```bash
python -m unittest tests/test_expense_manager.py -v
```

All 11 tests should pass (`OK`).

## Sample Usage

```
Date (YYYY-MM-DD): 2026-08-19
Category: Food
Description: Lunch
Amount: 180
Type (Income/Expense): Expense
Record added successfully:
[001] 2026-08-19 | Expense | Food            | -    180.00 | Lunch
```

## Testing Details

The test suite (`tests/test_expense_manager.py`) covers:
1. Adding a valid record
2. Rejecting invalid (negative/zero) amounts
3. Rejecting malformed or impossible dates
4. Rejecting missing/blank required fields
5. Rejecting an invalid entry type
6. Updating an existing record
7. Handling duplicate-looking entries (kept as separate records with unique IDs)
8. Deleting a non-existent record (error raised)
9. Filtering by category and date range
10. Verifying report calculations (totals, net balance, category summary)
11. Verifying data persists correctly across an application restart

## Limitations

- Single-user, local, file-based storage (no multi-user or network support)
- No currency conversion — amounts are treated as a single unit
- Category names are free-text (not restricted to a fixed list), so
  typos can create near-duplicate categories
- Command-line interface only (no GUI)

## Future Improvements

- Add a GUI (e.g. Tkinter) or web interface (e.g. Flask)
- Export reports to CSV/PDF
- Add budget limits with alerts when a category exceeds a threshold
- Add recurring transaction support
- Add multi-user profiles with separate data files
- Add data visualization (charts for category spend, monthly trend)

## Author

Learn Depth Machine Learning Internship — Track 1 Intern Submission
