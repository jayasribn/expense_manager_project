# Project Report: Personal Expense Manager

**Track:** Learn Depth Machine Learning Internship — Track 1, Level-4 Python Project Challenge
**Project Selected:** #2 — Personal Expense Manager

---

## 1. Problem Understanding

The task required building a system to manage personal expenses with full
CRUD (Create, Read, Update, Delete) capability, category-based
organization, filtering, and persistent storage — producing an "expense
ledger with totals and category reports" as the expected result.

Before writing any code, I identified the core entities and operations
needed:
- A **record** representing a single income or expense transaction, with a
  date, category, description, amount, and type.
- Operations to **add, view, update, and delete** records.
- **Filtering/searching** by category, type, date range, and keyword.
- **Sorting** by date or amount.
- **Reporting**: totals by type, category-wise breakdown, and monthly
  summaries.
- Data must **persist** across program runs (a real ledger isn't useful if
  it resets every time the program closes).

## 2. Proposed Approach

I decided on a layered, modular architecture rather than one large script,
so that responsibilities stay separated and the code stays testable and
readable:

- **`models.py`** — defines the `Expense` class (the data model) using
  OOP, including a static date-validation helper and dictionary
  conversion methods for JSON serialization.
- **`manager.py`** — the `ExpenseManager` class is the core engine. It
  owns the in-memory list of records, handles all validation, all CRUD
  logic, JSON file persistence, and report generation. A custom
  `ExpenseManagerError` exception is used so the CLI layer can catch and
  display clean error messages instead of crashing.
- **`cli.py`** — a thin presentation layer: a menu loop that collects user
  input, calls into `ExpenseManager`, and prints results. This keeps
  input/output concerns separate from business logic.
- **`main.py`** — the entry point that wires everything together.

This separation (data model / business logic / presentation) follows
standard software-development practice and makes each part independently
testable.

## 3. Implementation

Development followed the required process: **Understand → Analyse →
Design → Implement → Test → Document.**

Key implementation details:
- All records are stored as `Expense` objects in memory during a session
  and serialized to `data/expenses.json` after every write operation
  (add/update/delete), so the ledger is always up to date on disk.
- Record IDs are auto-incremented integers, computed from the maximum
  existing ID on load, so IDs stay unique even after deletions.
- Category-wise and monthly summaries are built using `collections.defaultdict`
  for clean aggregation without manual dictionary-key checks.
- The CLI uses a dictionary-based dispatch table (`actions = {"1": ..., "2": ...}`)
  instead of a long if/elif chain, making the menu easy to extend.

## 4. Important Technical Decisions

| Decision | Reasoning |
|---|---|
| JSON file for storage (not CSV or a database) | Native `json` support in Python, human-readable, naturally maps to Python dicts, no extra dependencies — satisfies the zero-cost requirement. |
| Amount always stored as a positive number, with `entry_type` (Income/Expense) as a separate field | Avoids sign-confusion bugs and makes "total by type" and "net balance" calculations straightforward. |
| Custom `ExpenseManagerError` exception | Lets validation errors be caught and shown as friendly messages in the CLI, rather than raw Python tracebacks. |
| Fail-safe loading (corrupt/missing JSON → start with empty ledger + warning) | Prevents the whole application from crashing if the data file is ever manually edited or deleted. |
| Duplicate entries are **not** auto-merged | Two visits to "Food" on the same day are legitimate separate transactions; the system flags nothing as a duplicate automatically, but each gets its own unique ID and audit trail. |
| Business logic (`ExpenseManager`) fully separated from I/O (`cli.py`) | Enables unit testing of all logic without needing to simulate `input()` calls. |

## 5. Testing Performed

Testing was done with Python's built-in `unittest` framework
(`tests/test_expense_manager.py`), covering 11 cases:

1. Adding a valid expense record
2. Rejecting negative/zero amounts
3. Rejecting malformed or impossible dates
4. Rejecting missing/blank required fields (category, description)
5. Rejecting an invalid entry type
6. Updating an existing record's fields
7. Two records with identical data are kept as separate entries with unique IDs
8. Deleting a non-existent record raises an error
9. Filtering by category and by date range
10. Verifying totals, net balance, and category-summary calculations
11. Verifying data survives a full reload from disk (simulated restart)

All 11 tests pass (`OK`, 0 failures). A manual end-to-end demo run
(adding records, triggering validation errors, filtering, and generating
reports) was also captured — see `screenshots/`.

## 6. Challenges Encountered

- **Deciding how to represent Income vs Expense without sign errors.**
  Early on I considered storing expenses as negative numbers, but this
  made validation ("amount must be positive") ambiguous. Switching to a
  positive `amount` + separate `entry_type` field resolved this cleanly.
- **Keeping the CLI testable.** Because `input()` calls are hard to unit
  test directly, I made sure every meaningful piece of logic lived in
  `ExpenseManager`, so tests never need to touch the CLI at all.
- **Handling a corrupted or missing data file gracefully** so the app
  doesn't crash on first run (no file yet) or after manual edits (bad
  JSON).

## 7. Solutions Implemented

- Adopted the amount + type model described above.
- Fully decoupled business logic from the presentation layer, verified by
  the fact that all 11 tests exercise `ExpenseManager` directly with zero
  CLI/input mocking required.
- Added a `try/except` around JSON loading that logs a warning and starts
  with an empty ledger instead of raising an unhandled exception.

## 8. Future Scope

- Add a graphical interface (Tkinter) or a small Flask web front-end.
- Export category/monthly reports to CSV or PDF.
- Add configurable budget limits with warnings when a category is exceeded.
- Support recurring transactions (e.g. monthly rent auto-added).
- Add basic data visualization (bar/pie charts of spending by category).
- Support multiple user profiles with separate ledgers.

---

**Deliverables included:** source code, `README.md`, automated test
suite (11 test cases), demo screenshots, and this project report.
