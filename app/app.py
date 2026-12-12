import sqlite3
from flask import Flask, request, render_template

app = Flask(__name__)
DB = "users.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    con.execute("DELETE FROM users")
    con.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin123')")
    con.execute("INSERT INTO users (username, password) VALUES ('alice', 'alicepass')")
    con.commit()
    con.close()

@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        con = sqlite3.connect(DB)
        # VULNERABLE: user input concatenated straight into the query
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        user = con.execute(query).fetchone()
        con.close()
        msg = f"Welcome {user[1]}!" if user else "Invalid credentials"
    return render_template("login.html", msg=msg)
@app.route("/search")
def search():
    q = request.args.get("q", "")
    # VULNERABLE: user input goes straight into HTML (CWE-79)
    return f"""
    <h2>Results for: {q}</h2>
    <form><input name="q"><button>Search</button></form>
    """

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
    