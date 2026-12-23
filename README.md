# Personal Expense Tracker

A command-line expense tracker built with Python. It supports multiple named expense sheets, such as personal expenses, monthly budgets, shopping, or trip expenses.

## Features

- Choose an existing expense sheet or create a new named sheet at startup
- Add expenses with a name, category, and amount
- Automatically record the date and time of each expense
- View expenses in the current sheet
- View the total amount spent
- View category-wise spending summaries
- Delete one or multiple expenses together
- Create and switch between expense sheets
- Archive and clear a sheet without losing its history
- Save data automatically using JSON
- Validate user input to prevent invalid entries and crashes

## Technologies Used

- Python
- JSON
- Python standard library modules:
  - `json`
  - `datetime`
  - `pathlib`
  - `re`
  - `math`

## How to Run

Make sure Python 3 is installed, then run:

    python expense_tracker.py

When the program starts, choose an existing sheet by entering its number, or type a new sheet name to create one.

## Data Storage

Expense data is stored locally in `expenses.json`.

When a sheet is archived and cleared, a timestamped copy is saved inside the `archives` folder. The archive contains:

- Sheet name
- Sheet creation date and time
- Archive date and time
- Number of expenses
- Total amount
- All expenses from the sheet

Personal expense data and archive files are excluded from Git using `.gitignore`.

## Concepts Practised

- Functions
- Lists and dictionaries
- Loops and conditional statements
- User input validation
- Exception handling
- File handling
- JSON serialization and deserialization
- Date and time handling
- Sorting and data aggregation
- Basic data migration from an older file format

## Future Improvements

- Build a web interface using Flask, HTML, and CSS
- Edit an existing expense
- Search and filter expenses
- Export expenses to CSV
- Add monthly spending reports
- Add charts for category-wise spending
