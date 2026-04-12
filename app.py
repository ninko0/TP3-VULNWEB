from flask import Flask, request, render_template_string
import sqlite3
import os
import subprocess

app = Flask(__name__)

# Vulnérabilité : clé secrète en dur (hardcoded secret)
app.secret_key = "supersecretkey123"
DB = "users.db"

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123')")
    conn.commit()
    conn.close()

# Vulnérabilité : injection SQL (pas de paramètre bindé)
@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        conn = sqlite3.connect(DB)
        # SQLI : concaténation directe
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        result = conn.execute(query).fetchone()
        conn.close()
        msg = "Bienvenue !" if result else "Identifiants invalides."
    return render_template_string("""
        <form method=post>
            <input name=username placeholder=username>
            <input name=password type=password placeholder=password>
            <button type=submit>Login</button>
        </form>
        <p>{{ msg }}</p>
    """, msg=msg)

# Vulnérabilité : XSS (render_template_string avec |safe)
@app.route("/hello")
def hello():
    name = request.args.get("name", "World")
    # XSS : injection directe sans échappement
    return render_template_string(f"<h1>Hello {name}!</h1>")

# Vulnérabilité : RCE via injection de commande shell
@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # RCE : shell=True avec entrée utilisateur
    output = subprocess.check_output(f"ping -c 1 {host}", shell=True, text=True)
    return f"<pre>{output}</pre>"

# Vulnérabilité : path traversal
@app.route("/read")
def read_file():
    filename = request.args.get("file", "readme.txt")
    # Path traversal : pas de validation du chemin
    with open(filename, "r") as f:
        return f"<pre>{f.read()}</pre>"

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
