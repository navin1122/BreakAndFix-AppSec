import os 
import sqlite3
from flask import Flask, request, render_template, session, redirect
from markupsafe import escape
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)
# VULNERABLE: hardcoded, guessable secret key (CWE-798)
# FIXED: secret key comes from the environment, or a random value, never hardcoded (CWE-798)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(24).hex()
DB = "users.db"


def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    con.execute("DELETE FROM users")
        # FIXED: store password hashes, never plaintext (CWE-256)
    con.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", generate_password_hash("admin123")))
    con.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("alice", generate_password_hash("alicepass")))
    con.execute("CREATE TABLE IF NOT EXISTS profiles (user_id INTEGER, email TEXT, secret_note TEXT)")
    con.execute("DELETE FROM profiles")
    con.execute("INSERT INTO profiles VALUES (1, 'admin@corp.local', 'Admin note: server backup key is BK-9921')")
    con.execute("INSERT INTO profiles VALUES (2, 'alice@corp.local', 'Alice note: my favourite colour is blue')")
    con.commit()
    con.close()


@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        con = sqlite3.connect(DB)
        user = con.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        con.close()
        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            msg = f"Welcome {user[1]}!"
        else:
            msg = "Invalid credentials"
    return render_template("login.html", msg=msg)


@app.route("/me")
def me():
    if "username" not in session:
        return redirect("/login")
    return f"<h2>Logged in as {session['username']} (id {session['user_id']})</h2><a href='/profile/1'>View profile 1</a>"


@app.route("/search")
def search():
    # FIXED: escape user input before putting it in HTML (CWE-79)
    q = escape(request.args.get("q", ""))
    return f"""
    <h2>Results for: {q}</h2>
    <form><input name="q"><button>Search</button></form>
    """


@app.route("/profile/<int:user_id>")
def profile(user_id):
    # FIXED: must be logged in, and can only view your own profile (CWE-639)
    if "user_id" not in session:
        return redirect("/login")
    if session["user_id"] != user_id:
        return "Forbidden: you can only view your own profile", 403
    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT email, secret_note FROM profiles WHERE user_id = ?", (user_id,)
    ).fetchone()
    con.close()
    if not row:
        return "Profile not found", 404
    return f"<h2>Profile {user_id}</h2><p>Email: {row[0]}</p><p>Note: {row[1]}</p>"


if __name__ == "__main__":
    init_db()
    app.run(debug=True)