import os
import sqlite3
from flask import Flask, request, render_template_string

app = Flask(__name__)

# Local in-memory database for testing only
conn = sqlite3.connect(":memory:", check_same_thread=False)
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, role TEXT)")
conn.executemany(
    "INSERT INTO users (username, role) VALUES (?, ?)",
    [("alice", "admin"), ("bob", "user")],
)
conn.commit()

BASE_DIR = os.path.abspath("./test_files")
os.makedirs(BASE_DIR, exist_ok=True)
with open(os.path.join(BASE_DIR, "readme.txt"), "w", encoding="utf-8") as f:
    f.write("Sample safe file.\n")


@app.route("/")
def home():
    # Intentionally vulnerable to Reflected XSS (raw string formatting)
    name = request.args.get("name", "guest")
    return f"<h1>Welcome, {name}!</h1>"


@app.route("/user")
def get_user():
    # Intentionally vulnerable to SQL Injection (string concatenation)
    username = request.args.get("username", "")
    query = f"SELECT id, username, role FROM users WHERE username = '{username}'"
    rows = conn.execute(query).fetchall()
    return {"query": query, "results": rows}


@app.route("/file")
def read_file():
    # Intentionally vulnerable to Path Traversal (no path normalization/check)
    filename = request.args.get("name", "readme.txt")
    target = os.path.join(BASE_DIR, filename)
    try:
        with open(target, "r", encoding="utf-8") as f:
            return f.read()
    except OSError as exc:
        return {"error": str(exc)}, 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
