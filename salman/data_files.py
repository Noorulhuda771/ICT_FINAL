# data_files.py
# Small helpers to read and write the SQLite database library.db
# (in the main folder, made by create_db.py, shared with the librarian portal).
#
# Tables the student portal uses:
#   READ only (the librarian portal fills them): books, added_books,
#                                                issued_books, returned_books, fines
#   READ and WRITE:                              students, book_requests

import os
import sqlite3

SALMAN_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_DIR = os.path.join(SALMAN_DIR, "..")
DB_FILE = os.path.join(MAIN_DIR, "library.db")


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


def run_change(sql, values):
    """Run an UPDATE (or other change) with ? placeholders and save it."""
    connection = sqlite3.connect(DB_FILE)
    connection.execute(sql, values)
    connection.commit()
    connection.close()


def clean(value):
    """Remove spaces and any < > marks, e.g. '<10070>' -> '10070'."""
    return str(value or "").strip().strip("<>").strip()
