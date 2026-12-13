"""Librarian Manager CLI implementation based on the supplied flowchart."""

import json
import os
from datetime import date


DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flowchart_library_data.json")
ADMIN_PASSWORD = "admin123"  # Demonstration password only; this is not secure authentication.

BOOKS = {
    "Journey into Space": {"category": "Science", "summary": "An introduction to planets and stars.", "available": 3},
    "The Human Body": {"category": "Science", "summary": "A guide to body parts and their functions.", "available": 2},
    "Short Stories": {"category": "Literature", "summary": "Stories about friendship and teamwork.", "available": 4},
    "Ancient Civilizations": {"category": "History", "summary": "A look at the achievements of the ancient world.", "available": 2},
    "Introduction to Programming": {"category": "Technology", "summary": "First ideas about algorithms and coding.", "available": 3},
}


def load_database():
    """Load account and book records from the local JSON database."""
    if not os.path.exists(DATA_FILE):
        return {"users": {}, "books": {name: book.copy() for name, book in BOOKS.items()}}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError):
        print("The saved database could not be read. A new database will be used.")
        return {"users": {}, "books": {name: book.copy() for name, book in BOOKS.items()}}

    if not isinstance(data, dict) or not isinstance(data.get("users"), dict):
        return {"users": {}, "books": {name: book.copy() for name, book in BOOKS.items()}}

    saved_books = data.get("books")
    books = {}
    for name, book in BOOKS.items():
        saved = saved_books.get(name, {}) if isinstance(saved_books, dict) else {}
        available = saved.get("available", book["available"]) if isinstance(saved, dict) else book["available"]
        if not isinstance(available, int) or available < 0:
            available = book["available"]
        books[name] = {
            "category": book["category"],
            "summary": book["summary"],
            "available": available,
        }

    users = {}
    for username, loans in data["users"].items():
        if not isinstance(username, str) or not isinstance(loans, list):
            continue
        valid_loans = []
        for loan in loans:
            if not isinstance(loan, dict):
                continue
            title = loan.get("title")
            borrowed = loan.get("borrowed")
            due = loan.get("due")
            if title not in books or not isinstance(borrowed, str) or not isinstance(due, str):
                continue
            try:
                borrowed_day = date.fromisoformat(borrowed)
                due_day = date.fromisoformat(due)
                if borrowed_day.isoformat() != borrowed or due_day.isoformat() != due or due_day < borrowed_day:
                    continue
            except ValueError:
                continue
            valid_loans.append({"title": title, "borrowed": borrowed, "due": due})
        users[username] = valid_loans

    return {"users": users, "books": books}


def save_database(database):
    """Save account and inventory records."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(database, file, ensure_ascii=False, indent=2)


def read_date(prompt):
    """Read a date in the required YYYY-MM-DD format."""
    while True:
        value = input(prompt).strip()
        try:
            parsed = date.fromisoformat(value)
            if parsed.isoformat() != value:
                raise ValueError
            return parsed
        except ValueError:
            print("Enter a valid date using YYYY-MM-DD, for example 2026-12-25.")


def sign_up(database):
    """Create an account using a name only."""
    name = input("Enter the name for the new account: ").strip()
    if not name:
        print("The name cannot be empty.")
        return False
    if name in database["users"]:
        print("An account with this name already exists. Please sign in.")
        return False

    database["users"][name] = []
    save_database(database)
    print("The name was added to the database. Please sign in.")
    return True


def sign_in(database):
    """Check the account name and optional administrator password."""
    name = input("Enter your account name: ").strip()
    if name not in database["users"]:
        print("Invalid account name. Try again or sign up first.")
        return None

    while True:
        admin_answer = input("Are you an admin? (yes/no): ").strip().lower()
        if admin_answer in ("yes", "y"):
            is_admin = True
            break
        if admin_answer in ("no", "n"):
            is_admin = False
            break
        print("Enter yes or no.")
    if is_admin:
        password = input("Enter the admin password: ")
        if password != ADMIN_PASSWORD:
            print("Invalid admin password. Please sign in again.")
            return None
        print("Admin password accepted.")

    return name


def days_remaining(due_date):
    """Return the number of days between today and a due date."""
    return (due_date - date.today()).days


def check_return_dates(database, username):
    """Show the status of every borrowed book and offer the return flow."""
    loans = database["users"].get(username, [])
    if not loans:
        print("No books to check.")
        return

    print("\nReturn-date check")
    for loan in loans:
        due_date = date.fromisoformat(loan["due"])
        remaining = days_remaining(due_date)
        if remaining > 0:
            print(loan["title"] + ": " + str(remaining) + " days remaining. Due on " + loan["due"] + ".")
        elif remaining == 0:
            print(loan["title"] + ": due today. Please return it today.")
        else:
            print(loan["title"] + ": overdue since " + loan["due"] + ".")

    answer = input("Would you like to return a book now? (yes/no): ").strip().lower()
    if answer in ("yes", "y"):
        return_books(database, username)


def borrow_books(database, username):
    """Display available books, record a loan, and update inventory."""
    while True:
        available_books = []
        print("\nAvailable books")
        for title, book in database["books"].items():
            if book["available"] > 0:
                available_books.append(title)
                print(str(len(available_books)) + ". " + title + " (" + book["category"] + ")")
                print("   " + book["summary"] + " Available copies: " + str(book["available"]))

        if not available_books:
            print("There are no available books right now.")
            return

        choice = input("Choose a book number, or press Enter to go back: ").strip()
        if not choice:
            return
        if not choice.isdigit() or int(choice) < 1 or int(choice) > len(available_books):
            print("That is not a valid book number.")
            return

        title = available_books[int(choice) - 1]
        borrowed = read_date("Borrow date (YYYY-MM-DD): ")
        due = read_date("Return date (YYYY-MM-DD): ")
        if borrowed < date.today():
            print("The borrow date cannot be in the past.")
            return
        if due < borrowed:
            print("The return date cannot be earlier than the borrow date.")
            return

        database["users"][username].append({
            "title": title,
            "borrowed": borrowed.isoformat(),
            "due": due.isoformat(),
        })
        database["books"][title]["available"] -= 1
        save_database(database)
        print("The book was borrowed and the available-copy count was updated.")

        another = input("Would you like to borrow another book? (yes/no): ").strip().lower()
        if another not in ("yes", "y"):
            return


def return_books(database, username):
    """Show borrowed books and allow a return on or after the due date."""
    loans = database["users"].get(username, [])
    if not loans:
        print("You have no borrowed books to return.")
        return

    print("\nYour borrowed books")
    for index, loan in enumerate(loans, start=1):
        print(str(index) + ". " + loan["title"] + " | Borrowed: " + loan["borrowed"] + " | Due: " + loan["due"])

    choice = input("Choose a book number to return, or press Enter to go back: ").strip()
    if not choice:
        return
    if not choice.isdigit() or int(choice) < 1 or int(choice) > len(loans):
        print("That is not a valid book number.")
        return

    index = int(choice) - 1
    loan = loans[index]
    remaining = days_remaining(date.fromisoformat(loan["due"]))
    if remaining > 0:
        print("This book is not due yet. Return it on or after " + loan["due"] + ".")
        print(str(remaining) + " days remaining.")
        return
    if remaining == 0:
        print("This book is due today.")
    else:
        print("This book is overdue. Its due date was " + loan["due"] + ".")

    confirmation = input("Confirm the return? (yes/no): ").strip().lower()
    if confirmation not in ("yes", "y"):
        return

    loans.pop(index)
    database["books"][loan["title"]]["available"] += 1
    save_database(database)
    print("The book was returned and the database was updated.")


def user_page(database, username):
    """Display the user menu and route to borrowing or returning."""
    while True:
        print("\nUser Page - " + username)
        print("1. Take a book")
        print("2. Return books")
        print("3. Check return dates")
        print("4. Sign out")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            borrow_books(database, username)
        elif choice == "2":
            return_books(database, username)
        elif choice == "3":
            check_return_dates(database, username)
        elif choice == "4":
            print("You have signed out.")
            return
        else:
            print("Choose 1, 2, 3, or 4.")


def main():
    """Run sign up, sign in, due-date checks, and the user page."""
    database = load_database()
    print("Librarian Manager")

    while True:
        print("\n1. Sign up")
        print("2. Sign in")
        print("3. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            sign_up(database)
        elif choice == "2":
            username = sign_in(database)
            if username:
                check_return_dates(database, username)
                user_page(database, username)
        elif choice == "3":
            print("Thank you for using Librarian Manager.")
            break
        else:
            print("Choose 1, 2, or 3.")


if __name__ == "__main__":
    main()
