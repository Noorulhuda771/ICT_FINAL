# library_tools.py
# Reads the library database (library.db) for the AI assistant:
#   find_books(question)  -> books that match the words in a student's question
#   library_overview()    -> how many books the library has in each subject area

import os
import sqlite3

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library.db")

# Dewey Decimal classes: the first digit of a call number says the subject area
SUBJECT_AREAS = {
    "0": "Computer science, information & general works",
    "1": "Philosophy & psychology",
    "2": "Religion",
    "3": "Social sciences (economics, law, education, politics)",
    "4": "Language",
    "5": "Science (maths, physics, chemistry, biology)",
    "6": "Technology (medicine, engineering, business, management)",
    "7": "Arts & recreation",
    "8": "Literature",
    "9": "History & geography",
}

# Common words that say nothing about the topic, so we do not search for them
COMMON_WORDS = {
    "the", "and", "for", "you", "have", "has", "any", "about", "book", "books", "want",
    "need", "what", "which", "who", "how", "can", "give", "show", "tell", "with", "from",
    "your", "library", "some", "find", "there", "this", "that", "are", "is", "do", "does",
    "me", "please", "good", "best", "recommend", "suggest", "on", "of", "in", "a", "an", "to",
}


def read_rows(sql, values=()):
    """Run a SELECT on library.db and return the rows as dictionaries."""
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    rows = connection.execute(sql, values).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def find_books(question, limit=10):
    """Return the books whose title, author or subjects share the most words with the question."""
    # 1. Take the useful words out of the question
    words = []
    for word in question.lower().replace("?", " ").replace(",", " ").replace(".", " ").split():
        if len(word) >= 3 and word not in COMMON_WORDS:
            words.append(word)
    if not words:
        return []

    # 2. Give every book a score: +1 for each question word found in its text
    books = read_rows("SELECT book_id, title, author, publication_year, subjects, notes, quantity FROM books")
    scored = []
    for book in books:
        text = " ".join(str(book[k] or "") for k in ("title", "author", "subjects", "notes")).lower()
        score = sum(1 for word in words if word in text)
        if score > 0:
            scored.append((score, book))

    # 3. Best matches first
    scored.sort(key=lambda pair: pair[0], reverse=True)
    best = [book for score, book in scored[:limit]]

    # 4. Add how many copies are on the shelf right now (copies - issued + returned)
    for book in best:
        issued = read_rows("SELECT COUNT(*) AS n FROM issued_books WHERE book_id = ?", (book["book_id"],))[0]["n"]
        returned = read_rows("SELECT COUNT(*) AS n FROM returned_books WHERE book_id = ?", (book["book_id"],))[0]["n"]
        book["available_now"] = book["quantity"] - (issued - returned)
    return best


def library_overview():
    """Return a short text: total books and the number of books in each subject area."""
    total = read_rows("SELECT COUNT(*) AS n FROM books")[0]["n"]
    lines = [f"The library has {total} books. Books per subject area (Dewey call numbers):"]
    for digit, name in SUBJECT_AREAS.items():
        count = read_rows("SELECT COUNT(*) AS n FROM books WHERE call_number LIKE ?", (digit + "%",))[0]["n"]
        lines.append(f"- {digit}00-{digit}99 {name}: {count} books")
    return "\n".join(lines)
