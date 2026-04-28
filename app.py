from pathlib import Path
import subprocess
import sys

import os
from flask import Flask, render_template, request, redirect, session, url_for


BASE_DIR = Path(__file__).resolve().parent
RESPONSE_FILE = BASE_DIR / "response.txt"
VIDEOS_DIR = BASE_DIR / "videos"

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-me")
GREETING_INPUTS = {"hi", "hello", "hey", "good morning", "good evening"}
GREETING_RESPONSE = "Hello! 👋 How can I help you with your course videos today?"
FOLLOWUP_PREFIXES = ("tell me more about", "explain", "what is")


def run_script(script_name: str, user_input: str | None = None) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return subprocess.run(
        [sys.executable, script_name],
        input=user_input,
        text=True,
        capture_output=True,
        cwd=BASE_DIR,
        env=env,
    )


@app.route("/", methods=["GET", "POST"])
def index():
    if "chat" not in session:
        session["chat"] = []

    question_error = ""
    current_question = ""

    if request.method == "POST":
        action = request.form.get("action")

        if action == "clear":
            session["chat"] = []
            return redirect(url_for("index"))

        if action == "ask":
            current_question = request.form.get("question", "").strip()

            if not current_question:
                question_error = "Please enter a question."
            else:
                chat = list(session.get("chat", []))
                normalized_question = current_question.casefold()
                is_followup_topic_query = normalized_question.startswith(FOLLOWUP_PREFIXES)
                if normalized_question in GREETING_INPUTS and not is_followup_topic_query:
                    chat.append(
                        {
                            "question": current_question,
                            "answer": GREETING_RESPONSE,
                        }
                    )
                    session["chat"] = chat
                    return redirect(url_for("index"))
                else:
                    result = run_script("process_incoming.py", user_input=f"{current_question}\n")
                    if result.returncode != 0:
                        error_output = (result.stderr or result.stdout or "Unknown error").strip()
                        question_error = f"Question processing failed.\n\n{error_output}"
                    else:
                        if RESPONSE_FILE.exists():
                            response_text = RESPONSE_FILE.read_text(encoding="utf-8").strip()
                        else:
                            response_text = ""
                            question_error = "The backend finished, but `response.txt` was not found."

                        chat.append(
                            {
                                "question": current_question,
                                "answer": response_text or "(empty response)",
                            }
                        )
                        session["chat"] = chat
                        return redirect(url_for("index"))

    videos = []
    if VIDEOS_DIR.exists() and VIDEOS_DIR.is_dir():
        videos = sorted(
            [item.name for item in VIDEOS_DIR.iterdir() if item.is_file()],
            key=str.lower,
        )

    return render_template(
        "index.html",
        question_error=question_error,
        current_question=current_question,
        chat=session.get("chat", []),
        videos=videos,
    )


if __name__ == "__main__":
    app.run(debug=True)
