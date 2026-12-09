# app.py
# AI LIBRARY ASSISTANT (Ibn Abbas module)
# A small Flask app that the main app.py serves under /assistant:
#   POST /assistant/chat                      -> the assistant's reply (JSON)
#   /assistant/static/chat_widget.js and .css -> the chat button shown on student pages

import os
import sys

from flask import Flask, request, jsonify, session

# Lets this file import chatbot.py and library_tools.py from the same folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chatbot import ask_assistant

app = Flask(__name__)
# Same secret key as the Student Portal, so we can see which student is logged in
app.secret_key = os.environ.get("SECRET_KEY", "change-this-dev-key")


@app.route("/chat", methods=["POST"])
def chat():
    # Only logged-in students can use the assistant (the free Groq key has a daily limit)
    if not session.get("student_id"):
        return jsonify(reply="Please log in to the Student Portal to use the assistant."), 401

    data = request.get_json(silent=True) or {}
    messages = data.get("messages")
    if not isinstance(messages, list):
        return jsonify(reply="Please type a question."), 400

    # Text of the page the student shared with "Share this page" (optional)
    page = data.get("page")
    page_text = page if isinstance(page, str) else ""

    return jsonify(reply=ask_assistant(messages, page_text))
