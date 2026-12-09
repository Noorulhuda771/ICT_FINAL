
from flask import Flask, render_template, request
import os, sqlite3, sys
from datetime import datetime

# HTML pages are in this same folder; the design (style.css) is shared with the Student Portal
app = Flask(__name__, template_folder=".", static_folder="../ibn_abbas/static")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# SQLite database shared with the Student Portal (made by create_db.py in the main folder).
# Tables used here: books, added_books, issued_books, returned_books, fines,
# students and book_requests (the last two are filled by the Student Portal).
MAIN_DIR = os.path.join(BASE_DIR, "..")
DB_FILE = os.path.join(MAIN_DIR, "library.db")

ADDED_FIELDS = ["book_id", "title", "author", "department", "isbn", "publication_year", "quantity", "shelf_number"]
ISSUED_FIELDS = ["student_id", "book_id", "available_quantity", "issue_date", "issue_time", "due_date"]
RETURNED_FIELDS = ["student_id", "book_id", "return_date", "return_time", "book_condition"]


# DATABASE FUNCTIONS
def read_table(table):
    """Return all rows of a table as a list of dictionaries, oldest first."""
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row  # lets us use row["title"]
    rows = connection.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall()
    connection.close()
    return [dict(row) for row in rows]


def add_record(table, record):
    """INSERT one row. The keys of the dictionary are the column names."""
    columns = ", ".join(record.keys())
    marks = ", ".join("?" for _ in record)  # one ? per value, so values are passed safely
    connection = sqlite3.connect(DB_FILE)
    connection.execute(f"INSERT INTO {table} ({columns}) VALUES ({marks})", list(record.values()))
    connection.commit()
    connection.close()


def set_added_book_quantity(book_id, quantity):
    """UPDATE the number of copies of a book added on the Add Book page."""
    connection = sqlite3.connect(DB_FILE)
    connection.execute("UPDATE added_books SET quantity = ? WHERE book_id = ?", (str(quantity), book_id))
    connection.commit()
    connection.close()


def get_original_books():
    """Read the book catalog (books table)."""
    books = []
    for row in read_table("books"):
        books.append({
            "book_id": row["book_id"], "title": row["title"],
            "isbn": row["isbn"], "language": row["language"] or "Not Available",
            "author": row["author"], "publication_year": row["publication_year"] or "Not Available",
            "shelf_number": "Not Assigned", "department": "Not Available",
            "quantity": str(row["quantity"]), "status": "Catalog Record"
        })
    return books


def get_all_books():
    books = get_original_books()
    for book in read_table("added_books"):
        book.update(language="Not Available", status="Added Book")
        books.append(book)
    return books


def get_active_issues():
    returned = {
        (r.get("student_id", "").strip(), r.get("book_id", "").strip())
        for r in read_table("returned_books")
    }
    return [
        r for r in read_table("issued_books")
        if (r.get("student_id", "").strip(), r.get("book_id", "").strip()) not in returned
    ]


def find_added_book(book_id):
    return next((b for b in read_table("added_books")
                 if b.get("book_id", "").strip() == book_id), None)


def book_exists(book_id):
    return any(b["book_id"] == book_id for b in get_original_books()) or find_added_book(book_id) is not None


def student_registered(student_id):
    """True if the student registered in the Student Portal."""
    return any(s.get("student_id", "").strip() == student_id for s in read_table("students"))


def pending_requests():
    """Student book requests that are not issued yet.
    A request counts as done once that book is issued to that student on/after the request date."""
    issued = read_table("issued_books")
    pending = []
    for r in read_table("book_requests"):
        done = any(
            i.get("student_id", "").strip() == r.get("student_id")
            and i.get("book_id", "").strip().strip("<>") == r.get("book_id")
            and i.get("issue_date", "") >= r.get("request_date", "")
            for i in issued
        )
        if not done:
            pending.append(r)
    return pending


def form_data(fields):
    return {f: request.form.get(f, "").strip() for f in fields}


# DASHBOARD
@app.route("/")
def home():
    original, added = get_original_books(), read_table("added_books")
    active = get_active_issues()
    available = sum(int(b.get("quantity", 0)) for b in added
                    if b.get("quantity", "").isdigit())

    returned = read_table("returned_books")
    recent = []

    for r in read_table("issued_books")[-5:][::-1]:
        is_returned = any(
            x.get("student_id") == r.get("student_id")
            and x.get("book_id") == r.get("book_id") for x in returned
        )
        recent.append({
            "student_id": r.get("student_id", ""),
            "book_id": r.get("book_id", ""),
            "issue_date": r.get("issue_date", ""),
            "due_date": r.get("due_date", ""),
            "status": "Returned" if is_returned else "Issued"
        })

    return render_template(
        "librarian_dashboard.html",
        total_books=len(original) + len(added),
        available_books=available, issued_books=len(active),
        pending_returns=len(active), recent_transactions=recent,
        student_requests=pending_requests()
    )


# SEARCH
@app.route("/search", methods=["GET"])
def search():
    keyword = request.args.get("keyword", "").strip().lower()
    results = []

    if keyword:
        for b in get_all_books():
            text = " ".join(str(b.get(k, "")) for k in
                            ["book_id", "title", "author", "isbn", "language"]).lower()
            if keyword in text:
                results.append(b)
            if len(results) >= 100:
                break

    return render_template("search_book.html", results=results, keyword=keyword)


# ADD BOOK
@app.route("/add", methods=["GET", "POST"])
def add_book():
    message = ""
    fields = ADDED_FIELDS

    if request.method == "POST":
        data = form_data(fields)

        if not all(data.values()):
            message = "Please fill in all fields."
        else:
            try:
                quantity, year = int(data["quantity"]), int(data["publication_year"])

                if quantity < 1:
                    message = "Quantity must be at least 1."
                elif year < 1:
                    message = "Please enter a valid publication year."
                elif book_exists(data["book_id"]):
                    message = "This Book ID already exists."
                else:
                    data.update(quantity=str(quantity), publication_year=str(year))
                    add_record("added_books", data)
                    message = "Book added successfully!"
            except ValueError:
                message = "Quantity and publication year must be numbers."

    return render_template("add_book.html", message=message)


# ISSUE BOOK
@app.route("/issue", methods=["GET", "POST"])
def issue():
    message = ""
    fields = ISSUED_FIELDS

    if request.method == "POST":
        data = form_data(fields)

        data["book_id"] = data["book_id"].strip("<>")  # accept "<10070>" or "10070"

        if not all(data.values()):
            message = "Please fill in all fields."
        elif not student_registered(data["student_id"]):
            message = "This Student ID is not registered in the Student Portal."
        elif not book_exists(data["book_id"]):
            message = "Book ID was not found in the library."
        else:
            try:
                quantity = int(data["available_quantity"])

                if quantity < 1:
                    message = "Available quantity must be at least 1."
                elif datetime.strptime(data["due_date"], "%Y-%m-%d") < datetime.strptime(data["issue_date"], "%Y-%m-%d"):
                    message = "Due date cannot be before issue date."
                else:
                    book = find_added_book(data["book_id"])

                    if book:
                        stock = int(book.get("quantity", 0))
                        if stock < 1:
                            message = "This book is currently out of stock."
                        else:
                            set_added_book_quantity(data["book_id"], stock - 1)

                    if not message:
                        add_record("issued_books", data)
                        message = "Book issued successfully!"
            except ValueError:
                message = "Please enter valid quantity and dates."

    return render_template("issue_book.html", message=message)


# RETURN BOOK
@app.route("/return", methods=["GET", "POST"])
def return_book():
    message = ""
    fields = RETURNED_FIELDS

    if request.method == "POST":
        data = form_data(fields)

        data["book_id"] = data["book_id"].strip("<>")  # same ID format as issue

        if not all(data.values()):
            message = "Please fill in all fields."
        elif data["book_condition"] not in ["Good", "Damaged"]:
            message = "Please select a valid book condition."
        else:
            active = get_active_issues()
            match = any(
                r.get("student_id", "").strip() == data["student_id"]
                and r.get("book_id", "").strip() == data["book_id"]
                for r in active
            )

            if not match:
                message = "No active issued book found for this student."
            else:
                add_record("returned_books", data)

                # A book in good condition goes back on the shelf (+1 copy)
                book = find_added_book(data["book_id"])
                if data["book_condition"] == "Good" and book:
                    try:
                        set_added_book_quantity(data["book_id"], int(book.get("quantity", 0)) + 1)
                    except ValueError:
                        set_added_book_quantity(data["book_id"], 1)

                message = "Book returned successfully!"

    return render_template("return_book.html", message=message)


# FINE MANAGEMENT
@app.route("/fine", methods=["GET", "POST"])
def fine_management():
    message = ""
    fields = ["student_id", "book_id", "late_days", "fine_per_day", "payment_status"]

    if request.method == "POST":
        data = form_data(fields)

        if not all(data.values()):
            message = "Please fill in all fields."
        elif data["payment_status"] not in ["Paid", "Unpaid"]:
            message = "Please select a valid payment status."
        else:
            try:
                days, rate = int(data["late_days"]), float(data["fine_per_day"])

                if days < 0 or rate < 0:
                    message = "Late days and fine per day cannot be negative."
                else:
                    total = days * rate
                    add_record("fines", {
                        "student_id": data["student_id"],
                        "book_id": data["book_id"],
                        "late_days": str(days),
                        "fine_per_day": str(rate),
                        "total_fine": f"{total:.2f}",
                        "payment_status": data["payment_status"]
                    })
                    message = f"Fine saved successfully! Total Fine: {total:.2f}"
            except ValueError:
                message = "Please enter valid numbers for late days and fine."

    return render_template("fine_management.html", message=message)


# RUN
if __name__ == "__main__":
    # Make sure library.db and its tables exist (create_db.py is in the main folder)
    sys.path.insert(0, MAIN_DIR)
    from create_db import setup_database
    setup_database()

    app.run(debug=True)
