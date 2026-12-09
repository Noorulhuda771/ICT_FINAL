#!/bin/sh
# run.sh - starts the whole Library Management System
# (home page + Librarian portal + Student portal, all from the main app.py)
# Usage:  sh run.sh     then open http://127.0.0.1:5000

# Go to the folder this script is in, so it works from anywhere
cd "$(dirname "$0")"

# Install Flask and the Groq SDK (for the AI assistant) if they are missing
python -c "import flask, groq" 2>/dev/null || python -m pip install flask groq

echo "Open http://127.0.0.1:5000  (press Ctrl+C to stop)"
python app.py
