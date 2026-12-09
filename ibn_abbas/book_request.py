# book_request.py
# Save a student's book request and list their requests.

from datetime import date

from data_files import read_table, add_record, clean
from book_search import find_book


def my_requests(student_id):
    """All requests made by this student, newest first.
    A request shows "Issued" once the librarian issues that book to the student
    on or after the request date."""
    issued = [r for r in read_table("issued_books") if r.get("student_id", "").strip() == student_id]

    rows = []
    for r in read_table("book_requests"):
        if r["student_id"] != student_id:
            continue
        for i in issued:
            if clean(i.get("book_id")) == r["book_id"] and i.get("issue_date", "") >= r["request_date"]:
                r["status"] = "Issued"
        rows.append(r)
    return rows[::-1]


def request_book(student_id, book_id):
    """Save a request. Returns (message, worked True/False)."""
    book_id = clean(book_id)
    if not book_id:
        return "Please enter a Book ID.", False

    book = find_book(book_id)
    if book is None:
        return "Book ID was not found in the library.", False

    # Stop the same student requesting the same book twice while it is still pending
    for r in my_requests(student_id):
        if r["book_id"] == book_id and r["status"] == "Pending":
            return "You have already requested this book.", False

    add_record("book_requests", {
        "student_id": student_id,
        "book_id": book_id,
        "title": book["title"],
        "request_date": date.today().isoformat(),
        "status": "Pending",  # the librarian approves it by issuing the book
    })

    if book["available"]:
        return "Request saved! Collect the book from the library desk.", True
    return "Request saved! The book is issued right now, you will get it when it is returned.", True
