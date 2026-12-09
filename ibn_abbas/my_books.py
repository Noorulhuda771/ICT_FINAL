# my_books.py
# The student's issued books, due dates and fines
# (read from the tables the librarian portal fills).

from datetime import date, datetime

from data_files import read_table, clean


def my_issued_books(student_id):
    """Books this student has right now, with days left / days late."""
    # How many times this student returned each book
    returned = {}
    for r in read_table("returned_books"):
        if r.get("student_id", "").strip() == student_id:
            book_id = clean(r.get("book_id"))
            returned[book_id] = returned.get(book_id, 0) + 1

    books = []
    today = date.today()
    for r in read_table("issued_books"):
        if r.get("student_id", "").strip() != student_id:
            continue
        book_id = clean(r.get("book_id"))

        # A return cancels one earlier issue of the same book
        if returned.get(book_id, 0) > 0:
            returned[book_id] -= 1
            continue

        due = datetime.strptime(r["due_date"], "%Y-%m-%d").date()
        days_left = (due - today).days
        books.append({
            "book_id": book_id,
            "issue_date": r.get("issue_date", ""),
            "due_date": r["due_date"],
            "days_left": days_left,
            "status": "Overdue" if days_left < 0 else "On time",
        })
    return books


def my_fines(student_id):
    """All fines the librarian saved for this student."""
    return [f for f in read_table("fines") if f.get("student_id", "").strip() == student_id]


def unpaid_total(fines):
    """Total of all unpaid fines."""
    total = 0.0
    for f in fines:
        if f.get("payment_status") == "Unpaid":
            total += float(f.get("total_fine") or 0)
    return total
