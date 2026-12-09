# chatbot.py
# The AI library assistant, using Groq's free API.
#
# How it works (one simple step at a time):
#   1. Look in library.db for books that match the student's question.
#   2. Put those books + a library overview (+ the page the student shared, if any)
#      into the instructions for the AI.
#   3. Send the conversation to Groq and return the AI's answer.

import os

from groq import Groq
import groq

from library_tools import find_books, library_overview

MODEL = "openai/gpt-oss-120b"       # a free Groq model this key can use
MAX_MESSAGES = 20                   # only the last 20 chat messages are sent
MAX_MESSAGE_LENGTH = 2000           # characters per message
MAX_PAGE_LENGTH = 4000              # characters of a shared page
# The .env file in the main project folder holds secrets, e.g. GROQ_API_KEY=gsk_...
ENV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")

INSTRUCTIONS = """You are the friendly library assistant of a university library, chatting with
students inside the Student Library Portal. Help them find books, understand what a book is
about and who it is useful for, and give simple study and research guidance.

Rules:
- Only say the library has a book if it is in the LIBRARY DATA below. Never invent titles or Book IDs.
- When you mention a library book, give its title, author and Book ID, and say if a copy is
  available now (available_now more than 0).
- You may explain what a book is about from your own knowledge; if you do not know it, say so.
- To borrow a book, the student opens "Request Book" in the menu and enters the Book ID.
  Issued books, due dates and fines are under "My Books".
- Recommend at most 5 books at a time (the best matches), one line each, unless asked for more.
- Always write a book as "Title - Author (Book ID 1234)" so the student can click the ID.

Book reviews: when asked to review a book, give a short honest review in this order:
  What it is about (1-2 sentences)
  Strengths: 2-3 points
  Weaknesses: 1-2 points
  Best for: who should read it
  AI rating: x/5
  Say clearly this is the AI's opinion, not a review from real readers.

Shared screen: if a "PAGE THE STUDENT IS LOOKING AT" section is below, the student clicked
"Share this page". Use it to explain the page or answer questions about what is on it.

- Keep answers short and easy to scan. Plain text only (no Markdown), use "-" for lists."""


def get_api_key():
    """Return GROQ_API_KEY from the environment, or from the .env file."""
    key = os.environ.get("GROQ_API_KEY", "")
    if not key and os.path.exists(ENV_FILE):
        with open(ENV_FILE) as f:
            for line in f:                       # each line looks like NAME=value
                name, _, value = line.partition("=")
                if name.strip() == "GROQ_API_KEY":
                    key = value
    return key.strip().strip('"').strip("'")


def clean_history(messages):
    """Keep only valid chat messages from the browser (it is user input, so check it)."""
    history = []
    for m in messages[-MAX_MESSAGES:]:
        if (isinstance(m, dict) and m.get("role") in ("user", "assistant")
                and isinstance(m.get("content"), str) and m["content"].strip()):
            history.append({"role": m["role"], "content": m["content"][:MAX_MESSAGE_LENGTH]})
    return history


def ask_assistant(messages, page_text=""):
    """Return the assistant's answer (text) to the conversation so far.
    page_text = text of the portal page the student shared (empty if not shared)."""
    history = clean_history(messages)
    if not history or history[-1]["role"] != "user":
        return "Please type a question."

    api_key = get_api_key()
    if not api_key:
        return "The assistant is not set up yet (no Groq API key). Please tell the librarian."

    # Step 1 + 2: find matching books and give them to the AI with the instructions
    question = history[-1]["content"]
    books = find_books(question)
    if books:
        book_lines = "\n".join(
            f"- Book ID {b['book_id']}: {b['title']} by {b['author'] or 'unknown'}"
            f" (year {b['publication_year'] or '?'}, subjects: {b['subjects'] or '-'},"
            f" copies available now: {b['available_now']})"
            for b in books
        )
    else:
        book_lines = "No books matched the words in this question."

    system_message = (INSTRUCTIONS
                      + "\n\nLIBRARY DATA\n" + library_overview()
                      + "\n\nBooks that match the student's question:\n" + book_lines)
    if page_text:
        system_message += "\n\nPAGE THE STUDENT IS LOOKING AT\n" + page_text[:MAX_PAGE_LENGTH]

    # Step 3: ask Groq
    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system_message}] + history,
            max_tokens=1024,
        )
        answer = response.choices[0].message.content or ""
        # The chat window shows plain text, so remove Markdown bold/italic stars
        return answer.replace("**", "").replace("*", "").strip()

    except groq.AuthenticationError:
        return "The Groq API key is not valid. Please tell the librarian."
    except groq.RateLimitError:
        return "The assistant is busy right now (free limit reached). Please try again in a minute."
    except groq.APIConnectionError:
        return "The assistant cannot reach the internet right now. Please try again later."
    except groq.APIStatusError as error:
        return f"The assistant had a problem (error {error.status_code}). Please try again."
