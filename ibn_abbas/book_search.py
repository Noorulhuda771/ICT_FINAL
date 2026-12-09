# book_search.py
# Load books, search them and check if a book is available.

from data_files import read_table, clean

MAX_RESULTS = 100  # show at most 100 books on one page


def load_all_books():
    """Return every book: the catalog + books added by the librarian."""
    books = []

    # Catalog books (books table, loaded from library.Data.csv)
    for book in read_table("books"):
        books.append({
            "book_id": book["book_id"],
            "title": book["title"],
            "author": book["author"],
            "isbn": book["isbn"],
            "quantity": book["quantity"],  # number of copies in the library
            "catalog": True,
        })

    # Books added through the librarian "Add Book" page
    for book in read_table("added_books"):
        books.append({
            "book_id": clean(book.get("book_id")),
            "title": book.get("title", "").strip(),
            "author": book.get("author", "").strip(),
            "isbn": book.get("isbn", "").strip(),
            "quantity": int(book["quantity"]) if book.get("quantity", "").isdigit() else 0,
            "catalog": False,
        })
    return books


def count_active_issues():
    """Return {book_id: copies currently issued} = times issued - times returned."""
    counts = {}
    for row in read_table("issued_books"):
        book_id = clean(row.get("book_id"))
        counts[book_id] = counts.get(book_id, 0) + 1
    for row in read_table("returned_books"):
        book_id = clean(row.get("book_id"))
        counts[book_id] = counts.get(book_id, 0) - 1
    return counts


def is_available(book, active_issues):
    """Added books: the librarian already lowers 'quantity' when issuing.
    Catalog books: available if copies - copies issued right now > 0."""
    if not book["catalog"]:
        return book["quantity"] > 0
    return book["quantity"] - active_issues.get(book["book_id"], 0) > 0


def add_availability(books):
    """Put an 'available' True/False value on each book."""
    active_issues = count_active_issues()
    for book in books:
        book["available"] = is_available(book, active_issues)
    return books


def search_books(keyword, search_by):
    """Search by 'title', 'author' or 'both'. Returns up to MAX_RESULTS books."""
    keyword = keyword.strip().lower()
    if not keyword:
        return []

    results = []
    for book in load_all_books():
        if search_by == "title":
            text = book["title"]
        elif search_by == "author":
            text = book["author"]
        else:
            text = book["title"] + " " + book["author"]

        if keyword in text.lower():
            results.append(book)
        if len(results) >= MAX_RESULTS:
            break
    return add_availability(results)


def available_books():
    """Return the first MAX_RESULTS books that are available right now."""
    books = add_availability(load_all_books())
    return [book for book in books if book["available"]][:MAX_RESULTS]


def find_book(book_id):
    """Return one book (with availability) by its ID, or None."""
    book_id = clean(book_id)
    for book in load_all_books():
        if book["book_id"] == book_id:
            return add_availability([book])[0]
    return None
