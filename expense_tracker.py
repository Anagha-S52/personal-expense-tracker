import json
import re
import math
from pathlib import Path
from datetime import datetime

DATA_FILE = Path(__file__).with_name("expenses.json")
ARCHIVE_DIR = Path(__file__).with_name("archives")
DEFAULT_SHEET_NAME = "Personal Expenses"


def current_timestamp():
    return datetime.now().isoformat(timespec="seconds")


def make_sheet(expenses=None):
    return {
        "created_at": current_timestamp(),
        "expenses": expenses if expenses is not None else []
    }


def default_data():
    return {
        "current_sheet": DEFAULT_SHEET_NAME,
        "sheets": {
            DEFAULT_SHEET_NAME: make_sheet()
        }
    }


def backup_invalid_data_file():
    backup_name = (
        f"expenses_backup_{datetime.now():%Y%m%d_%H%M%S}.json"
    )
    DATA_FILE.replace(DATA_FILE.with_name(backup_name))
    print(f"Warning: Old data file was backed up as {backup_name}.")


def load_data():
    if not DATA_FILE.exists():
        return default_data()

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            loaded_data = json.load(file)
    except (json.JSONDecodeError, OSError):
        backup_invalid_data_file()
        return default_data()

    # Migrate the old format, where expenses.json contained only a list.
    if isinstance(loaded_data, list):
        return {
            "current_sheet": DEFAULT_SHEET_NAME,
            "sheets": {
                DEFAULT_SHEET_NAME: make_sheet(loaded_data)
            }
        }

    if (
        isinstance(loaded_data, dict)
        and isinstance(loaded_data.get("sheets"), dict)
        and loaded_data["sheets"]
    ):
        for sheet_name, sheet in loaded_data["sheets"].items():
            if not isinstance(sheet, dict):
                loaded_data["sheets"][sheet_name] = make_sheet()
                continue

            sheet.setdefault("created_at", current_timestamp())

            if not isinstance(sheet.get("expenses"), list):
                sheet["expenses"] = []

        if loaded_data.get("current_sheet") not in loaded_data["sheets"]:
            loaded_data["current_sheet"] = next(
                iter(loaded_data["sheets"])
            )

        return loaded_data

    backup_invalid_data_file()
    return default_data()


def save_data():
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


data = load_data()
save_data()


def current_sheet_name():
    return data["current_sheet"]


def current_sheet():
    return data["sheets"][current_sheet_name()]


def current_expenses():
    return current_sheet()["expenses"]
def format_datetime(value):
    if not value:
        return "Date not recorded"

    try:
        return datetime.fromisoformat(value).strftime("%d %b %Y, %I:%M %p")
    except (TypeError, ValueError):
        return value

def show_menu():
    print("\n--- Personal Expense Tracker ---")
    print(f"Current sheet: {current_sheet_name()}")
    print("1. Add Expense")
    print("2. View Expenses")
    print("3. View Total")
    print("4. View Category Summary")
    print("5. Delete Expense(s)")
    print("6. Manage Sheets")
    print("7. Archive & Clear Current Sheet")
    print("8. Exit")


def add_expense():
    while True:
        name = input("Enter expense name: ").strip()
        if name:
            break
        print("Expense name cannot be empty.")

    while True:
        category = input("Enter category: ").strip().title()
        if category:
            break
        print("Category cannot be empty.")

    while True:
        try:
            amount = float(input("Enter amount: ₹"))

            if not math.isfinite(amount) or amount <= 0:
                print("Amount must be a valid number greater than 0.")
                continue

            break

        except ValueError:
            print("Please enter a valid number, like 250 or 250.50.")

    expense = {
    "name": name,
    "category": category,
    "amount": amount,
    "created_at": datetime.now().isoformat(timespec="seconds")
}

    current_expenses().append(expense)
    save_data()

    print(f"\nAdded: {name} | {category} | ₹{amount:.2f}")


def view_expenses():
    expenses = current_expenses()
    if not expenses:
        print("\nNo expenses added yet.")
        return

    print("\n--- Your Expenses ---")

    for index, expense in enumerate(expenses, start=1):
     print(
        f"{index}. {expense['name']} | "
        f"{expense['category']} | "
        f"₹{expense['amount']:.2f} | "
        f"{format_datetime(expense.get('created_at'))}"
    )

def view_total():
    expenses = current_expenses()
    if not expenses:
        print("\nNo expenses added yet.")
        return

    total = sum(expense["amount"] for expense in expenses)
    print(f"\nTotal spent: ₹{total:.2f}")

def view_category_summary():
    expenses = current_expenses()
    if not expenses:
        print("\nNo expenses added yet.")
        return

    category_totals = {}

    for expense in expenses:
        category = expense["category"].title()
        category_totals[category] = (
            category_totals.get(category, 0) + expense["amount"]
        )

    print("\n--- Category Summary ---")

    for category, total in sorted(
        category_totals.items(),
        key=lambda item: item[1],
        reverse=True
    ):
        print(f"{category}: ₹{total:.2f}")


def delete_expense():
    expenses = current_expenses()
    if not expenses:
        print("\nNo expenses added yet.")
        return

    view_expenses()

    while True:
        raw_choice = input(
            "\nEnter expense number(s) to delete, separated by commas "
            "(example: 3,5,6): "
        ).strip()

        parts = raw_choice.replace(",", " ").split()

        if not parts:
            print("Please enter at least one expense number.")
            continue

        try:
            choices = [int(part) for part in parts]
        except ValueError:
            print("Please enter only numbers separated by commas, like 3,5,6.")
            continue

        unique_choices = sorted(set(choices))

        if all(1 <= choice <= len(expenses) for choice in unique_choices):
            break

        print(f"Please enter numbers between 1 and {len(expenses)}.")

    removed_expenses = []

    for choice in sorted(unique_choices, reverse=True):
        removed_expenses.append(current_expenses().pop(choice - 1))

    save_data()

    print("\nDeleted:")

    for expense in reversed(removed_expenses):
        print(
            f"- {expense['name']} | "
            f"{expense['category']} | "
            f"₹{expense['amount']:.2f} | "
            f"{format_datetime(expense.get('created_at'))}"
        )
def view_sheets():
    print("\n--- Expense Sheets ---")

    for index, (sheet_name, sheet) in enumerate(
        data["sheets"].items(),
        start=1
    ):
        expenses = sheet["expenses"]
        total = sum(expense["amount"] for expense in expenses)
        marker = " (current)" if sheet_name == current_sheet_name() else ""

        print(
            f"{index}. {sheet_name}{marker} | "
            f"{len(expenses)} expense(s) | "
            f"₹{total:.2f} | "
            f"Created: {format_datetime(sheet.get('created_at'))}"
        )


def create_sheet():
    while True:
        sheet_name = input("Enter new sheet name: ").strip()

        if sheet_name:
            break

        print("Sheet name cannot be empty.")

    existing_name = next(
        (
            name
            for name in data["sheets"]
            if name.lower() == sheet_name.lower()
        ),
        None
    )

    if existing_name:
        print(f"A sheet named '{existing_name}' already exists.")
        return

    data["sheets"][sheet_name] = make_sheet()
    data["current_sheet"] = sheet_name
    save_data()

    print(f"\nCreated and switched to sheet: {sheet_name}")


def switch_sheet():
    view_sheets()

    sheet_names = list(data["sheets"].keys())

    while True:
        try:
            choice = int(input("\nEnter sheet number to switch to: "))

            if 1 <= choice <= len(sheet_names):
                break

            print(f"Please enter a number between 1 and {len(sheet_names)}.")

        except ValueError:
            print("Please enter a valid number.")

    data["current_sheet"] = sheet_names[choice - 1]
    save_data()

    print(f"\nSwitched to sheet: {current_sheet_name()}")


def manage_sheets():
    while True:
        print("\n--- Manage Sheets ---")
        print(f"Current sheet: {current_sheet_name()}")
        print("1. View Sheets")
        print("2. Create New Sheet")
        print("3. Switch Sheet")
        print("4. Back to Main Menu")

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            view_sheets()
        elif choice == "2":
            create_sheet()
        elif choice == "3":
            switch_sheet()
        elif choice == "4":
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")

def select_sheet():
    while True:
        print("\n--- Choose an Expense Sheet ---")
        view_sheets()

        choice = input(
            "\nEnter a sheet number, or type a new sheet name: "
        ).strip()

        if not choice:
            print("Please enter a sheet number or a new sheet name.")
            continue

        sheet_names = list(data["sheets"].keys())

        if choice.isdigit():
            sheet_number = int(choice)

            if 1 <= sheet_number <= len(sheet_names):
                data["current_sheet"] = sheet_names[sheet_number - 1]
                save_data()
                print(f"\nUsing sheet: {current_sheet_name()}")
                break

            print(
                f"Please enter a number between 1 and {len(sheet_names)}, "
                "or type a new sheet name."
            )
            continue

        existing_name = next(
            (
                name
                for name in data["sheets"]
                if name.lower() == choice.lower()
            ),
            None
        )

        if existing_name:
            data["current_sheet"] = existing_name
            save_data()
            print(f"\nUsing existing sheet: {existing_name}")
        else:
            data["sheets"][choice] = make_sheet()
            data["current_sheet"] = choice
            save_data()
            print(f"\nCreated and using new sheet: {choice}")

        break

def archive_and_clear_current_sheet():
    sheet_name = current_sheet_name()
    sheet = current_sheet()
    expenses = sheet["expenses"]

    if not expenses:
        print(f"\n'{sheet_name}' is already empty. Nothing to archive.")
        return

    total = sum(expense["amount"] for expense in expenses)

    print(f"\nSheet: {sheet_name}")
    print(f"Expenses: {len(expenses)}")
    print(f"Total: ₹{total:.2f}")
    print(
        "This will save an archive copy first, "
        "then clear the current sheet."
    )

    confirmation = input(
        "Type CLEAR to archive and clear this sheet: "
    ).strip()

    if confirmation.upper() != "CLEAR":
        print("Cancelled. Nothing was cleared.")
        return

    archived_at = datetime.now()

    safe_sheet_name = re.sub(
        r"[^A-Za-z0-9_-]+",
        "_",
        sheet_name
    ).strip("_") or "expense_sheet"

    archive_filename = (
        f"{safe_sheet_name}_"
        f"{archived_at:%Y%m%d_%H%M%S_%f}.json"
    )

    ARCHIVE_DIR.mkdir(exist_ok=True)
    archive_path = ARCHIVE_DIR / archive_filename

    archive_data = {
        "sheet_name": sheet_name,
        "sheet_created_at": sheet.get("created_at"),
        "archived_at": archived_at.isoformat(timespec="seconds"),
        "expense_count": len(expenses),
        "total": total,
        "expenses": list(expenses)
    }

    with archive_path.open("w", encoding="utf-8") as file:
        json.dump(archive_data, file, indent=2)

    expenses.clear()
    sheet["created_at"] = current_timestamp()
    save_data()

    print(f"\nArchived sheet saved to: {archive_path}")
    print(f"'{sheet_name}' has been cleared and is ready to use again.")
    select_sheet()

select_sheet()

while True:
    show_menu()

    choice = input("Enter your choice (1-8): ").strip()

    if choice == "1":
        add_expense()
    elif choice == "2":
        view_expenses()
    elif choice == "3":
        view_total()
    elif choice == "4":
        view_category_summary()
    elif choice == "5":
        delete_expense()
    elif choice == "6":
        manage_sheets()
    elif choice == "7":
        archive_and_clear_current_sheet()
    elif choice == "8":
        print("Goodbye!")
        break
    else:
        print("Invalid choice. Please enter a number from 1 to 8.")