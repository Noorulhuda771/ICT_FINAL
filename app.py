# app.py (main app)
# Runs the whole Library Management System as ONE website:
#   /            -> home page: choose a portal
#   /librarian/  -> Librarian / Admin portal  (noor_ul_huda folder)
#   /student/    -> Student portal            (ibn_abbas folder)
#   /assistant/  -> AI library assistant      (salman folder, chat button on student pages)
# Run:  python app.py   then open http://127.0.0.1:5000

import os
import sys
import importlib.util

from flask import Flask, render_template
from werkzeug.middleware.dispatcher import DispatcherMiddleware  # comes with Flask

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Make sure library.db and all its tables exist (books are loaded from the CSV the first time)
from create_db import setup_database
setup_database()


def load_app(folder):
    """Load the Flask 'app' from <folder>/app.py.
    Both modules call their file app.py, so we load each one by its path."""
    folder_path = os.path.join(BASE_DIR, folder)
    sys.path.insert(0, folder_path)  # lets ibn_abbas/app.py import its own files
    spec = importlib.util.spec_from_file_location(folder + "_app", os.path.join(folder_path, "app.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # Flask needs this to find the module's own folder (templates, static)
    spec.loader.exec_module(module)
    return module.app


librarian_app = load_app("noor_ul_huda")
student_app = load_app("ibn_abbas")
assistant_app = load_app("salman")

# The main app only shows the home page
app = Flask(__name__)


@app.route("/")
def home():
    return render_template("home.html")


# Send /librarian/..., /student/... and /assistant/... to the module apps
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    "/librarian": librarian_app,
    "/student": student_app,
    "/assistant": assistant_app,
})


if __name__ == "__main__":
    app.run(debug=True)
