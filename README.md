# Library Management System (ICT Final Project)

A university library website built with **Python, Flask, HTML/CSS and SQLite**.
It has one home page and three parts:

| Part | Folder | What it does |
|---|---|---|
| Librarian / Admin portal | `noor_ul_huda/` | Add and search books, issue and return books, manage fines, see student requests |
| Student portal | `ibn_abbas/` | Register, log in, search books, see available books, request a book, see issued books, due dates and fines, edit profile |
| AI library assistant | `salman/` | Chat button on student pages: finds books, gives book reviews, explains the page you are on |

All parts share one database, `library.db`, which is built from `noor_ul_huda/library.Data.csv`.

---

## 1. What you need

- **Python 3.10 or newer**: https://www.python.org/downloads/
  (on Windows, tick "Add Python to PATH" during install)
- **Flask** and **Groq** Python packages:

```
py -m pip install flask groq
```

> On Windows use `py`. On Mac/Linux use `python3` instead of `py` in every command.

## 2. Add the AI assistant key (optional)

The AI assistant uses Groq's free API. Without a key, everything else still works.
The chat will just say "not set up yet".

1. Create a free key at https://console.groq.com/keys
2. In the main project folder, make a file called **`.env`** with this one line:

```
GROQ_API_KEY=your_key_here
```

`.env` is in `.gitignore`, so the key is never uploaded to GitHub. Never put the key in the code.

## 3. Run the website

Open a terminal in the main project folder and run:

```
py app.py
```

Or, in Git Bash: `sh run.sh` (it also installs the packages if they are missing).

Then open **http://127.0.0.1:5000** in your browser. Press **Ctrl+C** in the terminal to stop.

The first time it starts, it creates `library.db` and loads the 3,510 books from the CSV.
This takes a second.

## 4. How to use it

| Address | Page |
|---|---|
| http://127.0.0.1:5000/ | Home: choose a portal |
| http://127.0.0.1:5000/student/ | Student portal |
| http://127.0.0.1:5000/librarian/ | Librarian / Admin portal |

A typical flow:

1. **Student:** Register, then log in. You land on your dashboard.
2. **Student:** Search for a book and click **Request**.
3. **Librarian:** The request appears on the dashboard. Open **Issue** and issue the book to that Student ID.
4. **Student:** **My Books** now shows the book and its due date.
5. **Librarian:** **Return** the book later, or add a fine under **Fines**. The student sees the fine on their dashboard.
6. **Student:** Click the **💬** button (bottom-right) to chat with the AI assistant. Try
   "Books about programming", "Give me a review of The Psychology of Money", or **📄 Explain this page**.

## 5. Useful commands

Reload the books from the CSV (keeps students, requests, issues and fines):

```
py create_db.py
```

Run only one part on its own (without the home page and the assistant):

```
cd ibn_abbas
py app.py          # student portal on http://127.0.0.1:5001

cd noor_ul_huda
py app.py          # librarian portal on http://127.0.0.1:5000
```

## 6. Project files

```
app.py              main app: home page + all three parts under one website
create_db.py        builds library.db (all tables) from the CSV
run.sh              installs packages and starts the app
templates/home.html the home page (choose a portal)

noor_ul_huda/       Librarian portal (app.py + HTML pages + library.Data.csv)
ibn_abbas/          Student portal
  app.py              routes (connects pages to the functions below)
  student_account.py  register, login, profile
  book_search.py      search books, availability
  book_request.py     book requests
  my_books.py         issued books, due dates, fines
  data_files.py       small helpers to read/write library.db
  templates/, static/ pages and the shared design (style.css)
salman/             AI library assistant
  app.py              /assistant/chat address
  chatbot.py          sends the question + matching books to Groq
  library_tools.py    finds books in library.db for a question
  static/             the chat window (JavaScript + CSS)
```

## 7. Problems?

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Use `py` instead of `python` |
| `No module named flask` / `groq` | Run `py -m pip install flask groq` |
| `Address already in use` / port 5000 busy | Another copy is already running. Close it, or open http://127.0.0.1:5000 |
| Chat says "not set up yet" | Add the `.env` file with your Groq key (step 2) |
| Chat says "busy / free limit reached" | The free Groq limit is used up. Wait a minute and try again |
| New changes don't show in the browser | Press **Ctrl+F5** to reload without cache |
| Want a fresh, empty database | Stop the app, delete `library.db`, start the app again (this deletes all students and records) |

---

Want the simple explanation of how everything works? Read **[docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md)**.
