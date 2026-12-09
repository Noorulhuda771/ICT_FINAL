# app.py
# MODULE 3: STUDENT MODULE (Flask routes)
# Run:  python app.py   then open http://127.0.0.1:5001
# Each route only connects a page to the functions in the other files.

import os
from datetime import date

from flask import Flask, render_template, request, redirect, url_for, session

from student_account import register_student, check_login, find_student, update_profile
from book_search import search_books, available_books, find_book
from book_request import request_book, my_requests
from my_books import my_issued_books, my_fines, unpaid_total

app = Flask(__name__)
# Secret key signs the login cookie. Set SECRET_KEY on a real server.
app.secret_key = os.environ.get("SECRET_KEY", "change-this-dev-key")


def current_student():
    """Return the logged-in student's ID, or None.
    If the account no longer exists, log the browser out."""
    student_id = session.get("student_id")
    if student_id and find_student(student_id) is None:
        session.clear()
        return None
    return student_id


# ---------------- REGISTRATION / LOGIN / LOGOUT ----------------

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    # Already logged in? Go straight to the dashboard instead of showing the login form again
    if current_student():
        return redirect(url_for("dashboard"))

    message = ""
    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()
        password = request.form.get("password", "")
        if check_login(student_id, password):
            session["student_id"] = student_id
            return redirect(url_for("dashboard"))
        message = "Wrong Student ID or password."
    return render_template("student_login.html", message=message)


@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""
    if request.method == "POST":
        message = register_student(request.form)
        if message == "":
            return render_template("student_login.html",
                                   message="Registration successful! Please login.")
    return render_template("student_register.html", message=message)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():
    student_id = current_student()
    if not student_id:
        return redirect(url_for("login"))

    issued = my_issued_books(student_id)
    fines = my_fines(student_id)
    pending = [r for r in my_requests(student_id) if r["status"] == "Pending"]

    return render_template(
        "student_dashboard.html",
        student=find_student(student_id),
        issued_count=len(issued),
        overdue_count=len([b for b in issued if b["status"] == "Overdue"]),
        pending_count=len(pending),
        unpaid=unpaid_total(fines),
    )


# ---------------- BOOKS ----------------

@app.route("/search")
def search():
    if not current_student():
        return redirect(url_for("login"))
    keyword = request.args.get("keyword", "")
    search_by = request.args.get("search_by", "both")
    results = search_books(keyword, search_by)
    return render_template("search_books.html", results=results,
                           keyword=keyword, search_by=search_by)


@app.route("/available")
def available():
    if not current_student():
        return redirect(url_for("login"))
    return render_template("available_books.html", books=available_books())


@app.route("/request", methods=["GET", "POST"])
def request_page():
    student_id = current_student()
    if not student_id:
        return redirect(url_for("login"))

    message, worked = "", False
    # Book ID can come from the form, or from a "Request" link (?book_id=...)
    book_id = request.form.get("book_id") or request.args.get("book_id", "")

    if request.method == "POST":
        message, worked = request_book(student_id, book_id)

    return render_template("request_book.html", message=message, worked=worked,
                           book_id=book_id, book=find_book(book_id) if book_id else None,
                           requests=my_requests(student_id))


# ---------------- MY BOOKS / FINES ----------------

@app.route("/my-books")
def my_books():
    student_id = current_student()
    if not student_id:
        return redirect(url_for("login"))
    fines = my_fines(student_id)
    return render_template("my_issued_books.html", books=my_issued_books(student_id),
                           fines=fines, unpaid=unpaid_total(fines), today=date.today())


# ---------------- PROFILE ----------------

@app.route("/profile", methods=["GET", "POST"])
def profile():
    student_id = current_student()
    if not student_id:
        return redirect(url_for("login"))

    message = ""
    if request.method == "POST":
        message = update_profile(student_id, request.form) or "Profile updated successfully!"

    return render_template("my_profile.html", student=find_student(student_id), message=message)


if __name__ == "__main__":
    # Make sure library.db and its tables exist (create_db.py is in the main folder)
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from create_db import setup_database
    setup_database()

    # Port 5001 so it can run next to the librarian module (port 5000)
    app.run(debug=True, port=5001)
