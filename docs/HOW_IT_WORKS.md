# How Our Library Website Works (Explained Simply)

This guide explains our project in very simple words, so that **anyone, even a child**, can understand it.
First you get the big picture, then what each team member built, and then how every part works.

---

## Part 1: The Big Picture 🌍

### Think of a real library

A real library has:

- 📚 **Shelves full of books**
- 👩‍💼 **A librarian** at the desk who lends books and takes them back
- 🧑‍🎓 **Students** who look for books and borrow them
- 📒 **A big notebook** where the librarian writes down who borrowed what

Our project is **the same library, but on a computer**. It is a website.

| Real library | Our website |
|---|---|
| Shelves of books | The list of **3,510 books** from our CSV file |
| The big notebook | The **database** file called `library.db` |
| The librarian's desk | The **Librarian / Admin portal** (Noor ul Huda) |
| The student at the counter | The **Student portal** (Ibn Abbas) |
| A helpful friend who knows every book | The **AI chatbot** (Salman) |

### The front door 🚪

When you open the website (http://127.0.0.1:5000), you first see the **home page**.
It is like the front door of the library, with two doors inside:

- 🚪 **"Open Admin Portal"** takes you to the Librarian portal.
- 🚪 **"Open Student Portal"** takes you to the Student portal.

### The one big notebook 📒

The most important idea: **everybody writes in the same notebook** (`library.db`).

- When a **student asks** for a book, it is written in the notebook.
- The **librarian reads** the notebook and sees the request.
- When the **librarian gives** the book, it is written in the notebook.
- The **student opens** "My Books" and sees the book there.

That is how the three parts "talk" to each other. They never talk directly; they all read and write the **same notebook**.

```
        Student portal  ───writes / reads───┐
                                            │
       Librarian portal ───writes / reads───┼──►  📒 library.db  (one shared notebook)
                                            │
            AI chatbot  ───────reads────────┘
```

### The notebook has pages (tables)

Our notebook (`library.db`) has 7 pages. Each page is called a **table**, like a page with rows and columns.

| Table (page) | What is written on it |
|---|---|
| `books` | All 3,510 books from the CSV: title, author, Book ID, how many copies |
| `added_books` | New books the librarian adds by hand |
| `students` | Every student who registered: ID, name, email, department, phone, secret password |
| `book_requests` | "Student 123 wants Book 10028" |
| `issued_books` | "Book 10028 was given to Student 123, bring it back by 20 Dec" |
| `returned_books` | "Student 123 brought back Book 10028 in Good condition" |
| `fines` | "Student 123 was 5 days late, fine is 50" |

---

## Part 2: Who Built What 👩‍💻🧑‍💻

Our team has three members. Each one has **their own folder**, like each child having their own drawer.

| Person | Folder | What they built | In one sentence |
|---|---|---|---|
| **Noor ul Huda** | `noor_ul_huda/` | Librarian / Admin portal | The librarian's desk: add books, give books, take books back, fines |
| **Ibn Abbas** | `ibn_abbas/` | Student portal | The student's side: sign up, log in, find books, ask for books, see your books |
| **Salman** | `salman/` | AI chatbot | A clever helper that answers questions about books |

And some **shared files** in the main folder glue everything together:

| File | What it does (simple) |
|---|---|
| `app.py` | The **main switch**. It turns on all three parts together as one website |
| `create_db.py` | **Builds the notebook**. It makes `library.db` and copies the 3,510 books into it |
| `templates/home.html` | The **front door** page with the two doors |
| `run.sh` | A **shortcut** that installs what is needed and starts the website |
| `.env` | A **secret box** with the chatbot's key. It is never uploaded to GitHub |

---

## Part 3: Noor ul Huda's Part: The Librarian Portal 👩‍💼

**Folder:** `noor_ul_huda/`
**Address:** http://127.0.0.1:5000/librarian/

This is the **librarian's desk**. The librarian uses it to run the library.

### The files

| File | What it is |
|---|---|
| `app.py` | The **brain** of the librarian side. Every button goes here |
| `base.html` | The **frame** around every page: the top menu bar and the colours |
| `librarian_dashboard.html` | The **main screen** with numbers and lists |
| `search_book.html` | The page to **search** for a book |
| `add_book.html` | The page to **add** a new book |
| `issue_book.html` | The page to **give** a book to a student |
| `return_book.html` | The page to **take back** a book |
| `fine_management.html` | The page to **write a fine** |
| `library.Data.csv` | The **original list** of all 3,510 books |

### What each page does

**1. Dashboard (the main screen) 📊**
Like a scoreboard. It shows:
- How many books there are, and how many are given out right now
- **Student Book Requests**: which students asked for which books
- The latest things that happened (books given, books returned)

**2. Search Book 🔍**
Type a word, like "Python", and it shows all books with that word.

**3. Add Book ➕**
The librarian fills in a form: Book ID, title, author, department, ISBN, year, how many copies, shelf number.
The computer checks:
- Is this Book ID **already used**? Then it says no, because two books can't have the same ID.
- Is the number of copies a real number?
If everything is OK, the book is written in the notebook.

**4. Issue Book (give a book) 📤**
The librarian types: Student ID, Book ID, the date today, the time, and the **due date** (the day it must come back).
The computer checks, like a careful guard:
- ❓ Is this student **registered**? Only students who signed up in the Student portal can borrow.
- ❓ Does this **book exist**?
- ❓ Is there a **copy left** on the shelf?
- ❓ Is the due date **after** today's date? You can't return a book before you borrow it!
If all answers are "yes", the book is given out and written in `issued_books`.

**5. Return Book (take a book back) 📥**
The librarian types the Student ID, Book ID, the date, and the **condition** of the book (Good, Damaged...).
It is written in `returned_books`, and the copy goes back "on the shelf".

**6. Fine Management 💰**
If a student is late, the librarian writes a fine:

```
total fine = late days × fine per day
example:     5 days   ×   10          = 50
```

The librarian also marks it **Paid** or **Unpaid**. The student sees it on their own dashboard.

---

## Part 4: Ibn Abbas's Part: The Student Portal 🧑‍🎓

**Folder:** `ibn_abbas/`
**Address:** http://127.0.0.1:5000/student/

This is the **student's side** of the library. Ibn Abbas split the work into small files, one job per file, so it is easy to read.

### The files

| File | Its one job |
|---|---|
| `app.py` | The **traffic police**: it decides which page to show for each address |
| `student_account.py` | **Accounts**: sign up, log in, change profile |
| `book_search.py` | **Finding books** and checking if a copy is free |
| `book_request.py` | **Asking** for a book |
| `my_books.py` | **My books**: books I borrowed, due dates, fines |
| `data_files.py` | **Notebook helpers**: small tools to read and write `library.db` |
| `templates/` | The **pages** you see (HTML) |
| `static/style.css` | The **paint and decoration** (colours, buttons). The librarian portal uses it too, so both look the same |

### What each page does

**1. Register (sign up) ✍️**
A new student fills in: Student ID, name, email, department, phone, and a password (typed twice).
The computer checks:
- Is something **empty**? Fill it in, please.
- Does the email look **real** (has an @)?
- Is the password at least **6 characters**?
- Do the two passwords **match**?
- Is this Student ID **already taken**?

🔒 **The secret password trick:** we never write the real password in the notebook.
We turn it into a scrambled code (called a **hash**), like turning `cat123` into `pbkdf2:sha256:...x9f2...`.
Even if someone reads the notebook, they can't see the password!

**2. Login 🔑**
Type your Student ID and password. The computer scrambles what you typed the same way
and checks if it matches the scrambled code in the notebook.
- ✅ Match: you go to your **dashboard**, and the website remembers you (this memory is called a **session**, like a wristband at a fun park).
- ❌ No match: "Wrong Student ID or password."
- If you are **already logged in** and open the login page again, it takes you straight to your dashboard.

**3. Dashboard (my home page) 🏠**
Shows your name, how many books you have, your unpaid fines, and your requests.

**4. Search Books 🔍**
Search by title, by author, or by both. Every book shows **Available** or **Not available**.

How does it know? Simple maths:

```
copies free now = total copies − (times given out − times returned)
example:          3            − (2               − 1)              = 2 free
```

**5. Available Books 📗**
A list of only the books that have at least one free copy.

**6. Request Book 🙋**
Type a Book ID and press Request. The computer checks the book exists and that you didn't already ask for it.
Then it is written in `book_requests` with status **Pending**.
The librarian sees it on her dashboard. When she gives you that book, your request changes to **Issued** by itself.

**7. My Books 📚**
Shows every book you borrowed, the **due date**, whether you returned it, and your **fines** (paid and unpaid).

**8. Profile 👤**
See and change your name, email, department, and phone.

**9. Logout 🚪**
Takes off your "wristband" (clears the session), so the next person can't use your account.

---

## Part 5: Salman's Part: The AI Chatbot 🤖

**Folder:** `salman/`
**Where:** the round **💬 button** at the bottom-right of every student page (only after you log in).

This is a **clever helper** that you can chat with, like texting a friend who has read every book in the library.

### The files

| File | Its one job |
|---|---|
| `app.py` | The **mailbox**: it receives your question at `/assistant/chat` and sends back the answer |
| `chatbot.py` | The **brain**: it prepares the question and asks the AI |
| `library_tools.py` | The **book finder**: it looks in `library.db` for books that match your question |
| `static/chat_widget.js` | The **chat window**: the bubbles, buttons and typing dots |
| `static/chat_widget.css` | The **look** of the chat window |

### What you can do with it

- 💬 **Ask anything about books:** "Do you have books about space?"
- ⭐ **Get a review:** "Give me a review of The Psychology of Money". It tells you what the book is about, good points, weak points, who should read it, and a score out of 5.
- 📄 **Share your screen (page):** click 📄 and the chatbot "sees" the page you are on, so you can ask "What does this page mean?"
- 🔗 **Click a Book ID** in the answer and it opens the Request Book page with that ID already filled in.
- Quick buttons: **📚 What books do you have?**, **💻 Programming books**, **⭐ Review a book**, **📄 Explain this page**.
- ⤢ makes the window bigger, 🗑 clears the chat.

### How it works, step by step (like a relay race 🏃)

```
 1. You type:  "books about python"
        │
 2. chat_widget.js sends your question to /assistant/chat
        │
 3. app.py checks: is this student logged in?  (no → "please log in")
        │
 4. library_tools.py looks in library.db for books with the word "python"
        │        and counts how many copies are free right now
        │
 5. chatbot.py puts together a message for the AI:
        │        - the rules ("only talk about books we really have", "be short")
        │        - a summary of the library
        │        - the matching books it found
        │        - the page you shared (if you clicked 📄)
        │        - your question
        │
 6. The message goes over the internet to Groq (a free AI service)
        │
 7. The AI writes the answer and sends it back
        │
 8. The answer appears in a chat bubble, with Book IDs turned into links
```

### Why step 4 is important 🧠

An AI sometimes **makes things up**. So we first find the **real books** in our library and tell the AI:
"Only talk about these books. Never invent a book or a Book ID."
That way the chatbot gives true answers about **our** library.

### The secret key 🔑

To use Groq, we need a **key**, like a password for the AI service.
It is kept in the `.env` file (the secret box). The `.gitignore` file makes sure it is **never uploaded** to GitHub.
If there is no key, the chatbot politely says it is "not set up yet". Everything else still works.

---

## Part 6: One Full Story, Start to End 📖

Let's follow **Ali**, a student, through the whole library:

1. 🚪 Ali opens the website and clicks **"Open Student Portal"**.
2. ✍️ He **registers** with ID `123`. His password is scrambled and saved in `students`.
3. 🔑 He **logs in** and sees his dashboard.
4. 🤖 He asks the chatbot: "Recommend a book about money." The chatbot finds *The Psychology of Money* (Book ID 10028) and says a copy is free.
5. 🔗 He clicks **Book ID 10028**. The Request page opens with the ID filled in. He presses **Request**. A row goes into `book_requests` as **Pending**.
6. 👩‍💼 The librarian opens her **dashboard** and sees "Student 123 wants Book 10028".
7. 📤 She **issues** the book with a due date. A row goes into `issued_books`.
8. 📚 Ali opens **My Books**: the book is there, with its due date. His request now says **Issued**.
9. ⏰ Ali returns it 5 days late. The librarian **returns** the book and writes a **fine** of 5 × 10 = 50.
10. 💰 Ali sees "Unpaid fines: 50" on his dashboard. He pays, and the librarian marks it **Paid**.

Every single step was written in the **same notebook** (`library.db`). That is the magic that connects everything! ✨

---

## Part 7: How the Website Starts ⚙️

When you type `py app.py`:

1. `app.py` calls `create_db.py`, which **builds the notebook** if it does not exist yet and fills it with 3,510 books from the CSV.
2. `app.py` **loads the three parts** (Noor ul Huda's, Ibn Abbas's, Salman's).
3. It gives each part its own **address**, like rooms in a house:

| Address | Room | Owner |
|---|---|---|
| `/` | Front door (home page) | shared |
| `/librarian/...` | Librarian's desk | Noor ul Huda |
| `/student/...` | Student area | Ibn Abbas |
| `/assistant/...` | Chatbot's room | Salman |

4. The website starts at http://127.0.0.1:5000. Press **Ctrl+C** to stop it.

---

## Part 8: Tiny Dictionary 📕

| Word | Simple meaning |
|---|---|
| **Website** | Pages you open in a browser like Chrome |
| **Python** | The language we wrote the computer instructions in |
| **Flask** | A Python helper that turns our code into a website |
| **HTML** | The language of web pages (what you see) |
| **CSS** | The paint and decoration of web pages |
| **JavaScript** | Makes pages move and react (our chat window) |
| **Database** | A notebook the computer keeps (ours is `library.db`) |
| **Table** | One page of the notebook, with rows and columns |
| **SQLite** | The kind of notebook we use: just one simple file |
| **CSV** | A simple list file, like a spreadsheet, where our 3,510 books came from |
| **Session** | The website remembering you are logged in (like a wristband) |
| **Hash** | A scrambled code that hides a password |
| **AI** | A computer program that can understand and write sentences |
| **API key** | A secret password that lets our website use the AI service |
| **Route** | An address on the website, like `/student/login` |
| **GitHub** | A website where we keep and share our code |

---

**To run the project, see [README.md](../README.md).**
