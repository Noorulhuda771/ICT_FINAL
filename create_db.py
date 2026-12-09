# create_db.py
# Creates the SQLite database library.db that BOTH portals use.
#   python create_db.py   -> makes any missing tables and (re)loads the books from the CSV
#
# Tables:
#   books           book catalog, loaded from noor_ul_huda/library.Data.csv
#   added_books     books added on the librarian "Add Book" page
#   issued_books    books issued to students
#   returned_books  books returned by students
#   fines           fines saved by the librarian
#   students        students registered in the Student Portal
#   book_requests   book requests sent by students
#
# The record tables keep every value as TEXT (like the old CSV files did),
# so the Python code works with the same strings as before.
#
# library.Data.csv has NO header row. Its 18 columns are:
#   0 title          1 material type   2 edition        3 ISBN
#   4 publisher      5 year            6 pages          7 series
#   8 call number    9 language        10 place         11 classification
#   12 notes         13 cover image    14 other authors 15 author(s) like <A><B>
#   16 subjects      17 copy numbers like <10028><10029> (one number per copy)

import csv
import os
import re
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "noor_ul_huda", "library.Data.csv")
DB_FILE = os.path.join(BASE_DIR, "library.db")


def create_tables(cursor):
    """Create every table that does not exist yet. Existing data is kept."""
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            book_id          TEXT PRIMARY KEY,  -- first copy number, e.g. 10028
            copy_ids         TEXT,              -- all copy numbers, e.g. 10028, 10029
            quantity         INTEGER,           -- how many copies the library has
            title            TEXT NOT NULL,
            author           TEXT,
            other_authors    TEXT,
            isbn             TEXT,
            publisher        TEXT,
            publication_year TEXT,
            edition          TEXT,
            pages            TEXT,
            series           TEXT,
            language         TEXT,
            call_number      TEXT,
            place            TEXT,
            material_type    TEXT,
            subjects         TEXT,
            notes            TEXT,
            cover_image      TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS added_books (
            book_id TEXT PRIMARY KEY, title TEXT, author TEXT, department TEXT,
            isbn TEXT, publication_year TEXT, quantity TEXT, shelf_number TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS issued_books (
            student_id TEXT, book_id TEXT, available_quantity TEXT,
            issue_date TEXT, issue_time TEXT, due_date TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS returned_books (
            student_id TEXT, book_id TEXT, return_date TEXT,
            return_time TEXT, book_condition TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fines (
            student_id TEXT, book_id TEXT, late_days TEXT,
            fine_per_day TEXT, total_fine TEXT, payment_status TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY, name TEXT, email TEXT,
            department TEXT, phone TEXT, password_hash TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS book_requests (
            student_id TEXT, book_id TEXT, title TEXT,
            request_date TEXT, status TEXT
        )
    """)


def split_marks(text):
    """'<Burg, Bob><Bob Burg>' -> ['Burg, Bob', 'Bob Burg']"""
    return [part.strip() for part in re.findall(r"<([^>]*)>", text) if part.strip()]


def load_books(cursor):
    """Empty the books table and fill it again from library.Data.csv."""
    cursor.execute("DELETE FROM books")

    count = 0
    with open(CSV_FILE, newline="", encoding="utf-8-sig") as f:
        for row_number, row in enumerate(csv.reader(f), start=1):
            if len(row) < 18 or not row[0].strip():
                continue  # skip broken or empty rows

            copies = split_marks(row[17])
            # 31 books have no copy number: give them an ID from their row number
            book_id = copies[0] if copies else "NOID-" + str(row_number)

            cursor.execute(
                "INSERT INTO books VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    book_id,
                    ", ".join(copies),
                    max(len(copies), 1),
                    row[0].strip(),                      # title
                    "; ".join(split_marks(row[15])),     # author
                    row[14].strip(),                     # other authors
                    row[3].strip(),                      # isbn
                    row[4].strip(),                      # publisher
                    row[5].strip(),                      # year
                    row[2].strip(),                      # edition
                    row[6].strip(),                      # pages
                    row[7].strip(),                      # series
                    # 110 rows have the label "Call Number" here instead of a language
                    "" if row[9].strip() == "Call Number" else row[9].strip(),  # language
                    row[8].strip(),                      # call number
                    row[10].strip(),                     # place
                    row[1].strip(),                      # material type
                    "; ".join(split_marks(row[16])),     # subjects
                    row[12].strip(),                     # notes
                    row[13].strip(),                     # cover image
                ),
            )
            count += 1
    print("Loaded", count, "books into library.db")


def setup_database(reload_books=False):
    """Make sure all tables exist. Load the books from the CSV if the
    books table is empty (first run) or if reload_books is True."""
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    create_tables(cursor)

    if reload_books or cursor.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
        load_books(cursor)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    setup_database(reload_books=True)
