"""
insecure_app.py
--------------------------------------
This file intentionally contains multiple COMMON security mistakes.
Use it for secure-coding practice and code-review exercises only.
DO NOT use this code in any real system.
"""

import os
import sqlite3
import pickle
import hashlib
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer


# ---------------------------------------------------------
# 1. GLOBAL CONFIG (INSECURE)
# ---------------------------------------------------------

# ❌ Hardcoded secret (BAD)
SECRET_KEY = "my_super_secret_key_123"

# ❌ Hardcoded database file name
DB_PATH = "users.db"


# ---------------------------------------------------------
# 2. DATABASE FUNCTIONS (INTENTIONALLY INSECURE)
# ---------------------------------------------------------

def init_db():
    """Create a simple users table."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.commit()
    conn.close()


def add_user(username, password):
    """
    ❌ INSECURE: Password stored in plain text.
    ❌ INSECURE: No input validation.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # ❌ no hashing
    c.execute(f"INSERT INTO users (username, password) VALUES ('{username}', '{password}')")

    conn.commit()
    conn.close()


def get_user(username):
    """
    ❌ SQL Injection Vulnerable: Direct string concatenation.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    query = "SELECT * FROM users WHERE username = '" + username + "'"  # ❌ vulnerable
    print("[DEBUG] Executing query:", query)

    c.execute(query)
    result = c.fetchone()
    conn.close()
    return result


# ---------------------------------------------------------
# 3. FILE OPERATIONS (INSECURE)
# ---------------------------------------------------------

def save_session(data):
    """
    ❌ INSECURE: Using pickle on untrusted data.
    """
    with open("session.dat", "wb") as f:
        pickle.dump(data, f)


def load_session():
    """
    ❌ INSECURE: Loading pickle without validation.
    """
    if not os.path.exists("session.dat"):
        return None
    with open("session.dat", "rb") as f:
        return pickle.load(f)


# ---------------------------------------------------------
# 4. SYSTEM COMMANDS (INSECURE)
# ---------------------------------------------------------

def list_directory(path):
    """
    ❌ INSECURE: Command injection vulnerability.
    """
    cmd = "ls " + path  # ❌ vulnerable
    print("[DEBUG] Running:", cmd)
    return os.system(cmd)


def search_text_grep(keyword, file):
    """
    ❌ INSECURE: Another command injection example.
    """
    return subprocess.getoutput(f"grep '{keyword}' {file}")  # ❌ vulnerable


# ---------------------------------------------------------
# 5. UNSAFE CRYPTO (INSECURE)
# ---------------------------------------------------------

def weak_hash(password):
    """
    ❌ INSECURE: Using MD5 for password hashing.
    """
    return hashlib.md5(password.encode()).hexdigest()


# ---------------------------------------------------------
# 6. MINI HTTP SERVER WITH MULTIPLE ISSUES
# ---------------------------------------------------------

class InsecureHandler(BaseHTTPRequestHandler):
    """
    This handler demonstrates multiple security flaws:
    - ❌ Reflective XSS
    - ❌ Leaks debugging info
    - ❌ SQL injection through query params
    - ❌ Directory traversal via file reading
    """

    def do_GET(self):
        try:
            # Example: /?user=admin
            if "user=" in self.path:
                username = self.path.split("user=")[-1]

                # ❌ SQL injection
                user = get_user(username)

                # ❌ XSS — reflect user input directly into HTML
                self.respond(f"<h1>Hello {username}</h1><p>User data: {user}</p>")
                return

            # Example: /read?file=../../etc/passwd
            if "read?file=" in self.path:
                filename = self.path.split("file=")[-1]

                # ❌ No validation → directory traversal
                try:
                    with open(filename, "r") as f:
                        content = f.read()
                except:
                    content = "Error opening file."

                # ❌ direct reflection of content
                self.respond(f"<pre>{content}</pre>")
                return

            # Default page
            self.respond("<h1>Insecure Test Server</h1>")

        except Exception as e:
            # ❌ Exposes exceptions to client
            self.respond(f"<h1>Error:</h1><pre>{e}</pre>")

    def respond(self, content):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(content.encode())


# ---------------------------------------------------------
# 7. MAIN
# ---------------------------------------------------------

def main():
    print("Initializing insecure demo server...")
    init_db()
    add_user("admin", "password123")  # ❌ plain text password

    server = HTTPServer(("127.0.0.1", 8080), InsecureHandler)
    print("Server running on http://127.0.0.1:8080")
    print("WARNING: This server is intentionally insecure and should not be used for anything real!!")

    server.serve_forever()


if __name__ == "__main__":
    main()
