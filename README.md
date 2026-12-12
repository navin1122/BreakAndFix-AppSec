# BreakAndFix-AppSec

A small Flask app that I deliberately made vulnerable, exploited, and then fixed.
Each flaw has an exploit on the `vulnerable` branch and a patch on the `secure` branch.

## Branches
- `vulnerable`: the app with 4 flaws
- `secure`: the same app with all 4 fixed

## Findings

| # | Vulnerability | CWE | Where | Exploit | Fix |
|---|---|---|---|---|---|
| 1 | SQL injection | CWE-89 | `/login` | username `admin' --` | Parameterized query |
| 2 | Reflected XSS | CWE-79 | `/search` | `<script>alert('XSS')</script>` | Escape user input |
| 3 | IDOR | CWE-639 | `/profile/<id>` | Logged in as Alice, open `/profile/1` | Ownership check (403) |
| 4 | Broken authentication | CWE-798, CWE-256 | sessions, passwords | Guessable secret key, plaintext passwords | Random secret key, password hashing |

## Run it

```
pip install -r app/requirements.txt
cd app
python app.py
```

Open http://127.0.0.1:5000/login

Test users: `admin` / `admin123`, `alice` / `alicepass`

## Tools
Python, Flask, SQLite

## Screenshots

### 1. SQL injection
![SQLi exploit](docs/sqli-exploit.png)
![SQLi fixed](docs/sqli-fixed.png)

### 2. Reflected XSS
![XSS exploit](docs/xss-exploit.png)
![XSS fixed](docs/xss-fixed.png)

### 3. IDOR
![IDOR exploit](docs/idor-exploit.png)
![IDOR fixed](docs/idor-fixed.png)

### 4. Broken authentication
![Auth exploit](docs/auth-exploit.jpg)
![Auth fixed](docs/auth-fixed.png)