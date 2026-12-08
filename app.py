
from flask import Flask, render_template, request
import csv, os
from datetime import datetime

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_FILE = os.path.join(BASE_DIR, "library.Data.csv")
ADDED_FILE = os.path.join(BASE_DIR, "added_books.csv")
ISSUED_FILE = os.path.join(BASE_DIR, "issued_books.csv")
RETURNED_FILE = os.path.join(BASE_DIR, "returned_books.csv")
FINES_FILE = os.path.join(BASE_DIR, "fines.csv")

ADDED_FIELDS = ["book_id", "title", "author", "department", "isbn", "publication_year", "quantity", "shelf_number"]
ISSUED_FIELDS = ["student_id", "book_id", "available_quantity", "issue_date", "issue_time", "due_date"]
RETURNED_FIELDS = ["student_id", "book_id", "return_date", "return_time", "book_condition"]
FINE_FIELDS = ["student_id", "book_id", "late_days", "fine_per_day", "total_fine", "payment_status"]


# CSV FUNCTIONS
def read_csv_file(filename):
    if not os.path.exists(filename):
        return []
    with open(filename, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv_file(filename, fields, records):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def create_csv_file(filename, fields):
    if not os.path.exists(filename):
        write_csv_file(filename, fields, [])


def get_original_books():
    books = []
    if not os.path.exists(CSV_FILE):
        return books

    with open(CSV_FILE, newline="", encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if len(row) > 17:
                books.append({
                    "book_id": row[17].strip(), "title": row[0].strip(),
                    "isbn": row[3].strip(), "language": row[9].strip(),
                    "author": row[15].strip(), "publication_year": "Not Available",
                    "shelf_number": "Not Assigned", "department": "Not Available",
                    "quantity": "Not Available", "status": "Catalog Record"
                })
    return books


def get_all_books():
    books = get_original_books()
    for book in read_csv_file(ADDED_FILE):
        book.update(language="Not Available", status="Added Book")
        books.append(book)
    return books


def get_active_issues():
    returned = {
        (r.get("student_id", "").strip(), r.get("book_id", "").strip())
        for r in read_csv_file(RETURNED_FILE)
    }
    return [
        r for r in read_csv_file(ISSUED_FILE)
        if (r.get("student_id", "").strip(), r.get("book_id", "").strip()) not in returned
    ]


def find_added_book(book_id):
    return next((b for b in read_csv_file(ADDED_FILE)
                 if b.get("book_id", "").strip() == book_id), None)


def book_exists(book_id):
    return any(b["book_id"] == book_id for b in get_original_books()) or find_added_book(book_id) is not None


def form_data(fields):
    return {f: request.form.get(f, "").strip() for f in fields}


# DASHBOARD
@app.route("/")
def home():
    original, added = get_original_books(), read_csv_file(ADDED_FILE)
    active = get_active_issues()
    available = sum(int(b.get("quantity", 0)) for b in added
                    if b.get("quantity", "").isdigit())

    returned = read_csv_file(RETURNED_FILE)
    recent = []

    for r in read_csv_file(ISSUED_FILE)[-5:][::-1]:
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
        pending_returns=len(active), recent_transactions=recent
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
                    books = read_csv_file(ADDED_FILE)
                    books.append(data)
                    write_csv_file(ADDED_FILE, ADDED_FIELDS, books)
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

        if not all(data.values()):
            message = "Please fill in all fields."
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
                            books = read_csv_file(ADDED_FILE)
                            for b in books:
                                if b.get("book_id", "").strip() == data["book_id"]:
                                    b["quantity"] = str(stock - 1)
                                    break
                            write_csv_file(ADDED_FILE, ADDED_FIELDS, books)

                    if not message:
                        records = read_csv_file(ISSUED_FILE)
                        records.append(data)
                        write_csv_file(ISSUED_FILE, ISSUED_FIELDS, records)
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
                records = read_csv_file(RETURNED_FILE)
                records.append(data)
                write_csv_file(RETURNED_FILE, RETURNED_FIELDS, records)

                if data["book_condition"] == "Good":
                    books = read_csv_file(ADDED_FILE)
                    for b in books:
                        if b.get("book_id", "").strip() == data["book_id"]:
                            try:
                                b["quantity"] = str(int(b.get("quantity", 0)) + 1)
                            except ValueError:
                                b["quantity"] = "1"
                            break
                    write_csv_file(ADDED_FILE, ADDED_FIELDS, books)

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
                    records = read_csv_file(FINES_FILE)
                    records.append({
                        "student_id": data["student_id"],
                        "book_id": data["book_id"],
                        "late_days": str(days),
                        "fine_per_day": str(rate),
                        "total_fine": f"{total:.2f}",
                        "payment_status": data["payment_status"]
                    })
                    write_csv_file(FINES_FILE, FINE_FIELDS, records)
                    message = f"Fine saved successfully! Total Fine: {total:.2f}"
            except ValueError:
                message = "Please enter valid numbers for late days and fine."

    return render_template("fine_management.html", message=message)


# RUN
if __name__ == "__main__":
    for file, fields in [
        (ADDED_FILE, ADDED_FIELDS),
        (ISSUED_FILE, ISSUED_FIELDS),
        (RETURNED_FILE, RETURNED_FIELDS),
        (FINES_FILE, FINE_FIELDS)
    ]:
        create_csv_file(file, fields)

    app.run(debug=True)
