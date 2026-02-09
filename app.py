from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from datetime import datetime, timedelta
import random
import string
import sqlite3

def get_db():
    conn = sqlite3.connect("logs.db")
    conn.row_factory = sqlite3.Row
    return conn


app = Flask(__name__)
app.secret_key = "secure_demo_key"



# -------------------------
# OTP Verification
# -------------------------
@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():
    contact = session.get("contact")
    if not contact:
        return redirect(url_for("register"))

    if request.method == "POST":
        entered_otp = request.form["otp"]
        record = pending_users.get(contact)

        if not record or datetime.now() > record["expiry"]:
            return "OTP Expired. Try again."

        if entered_otp == record["otp"]:
            return redirect(url_for("create_credentials"))

        return "Invalid OTP"

    return render_template("verify_otp.html")

# -------------------------
# Create Username & Password
# -------------------------
@app.route("/create-credentials", methods=["GET", "POST"])
def create_credentials():
    contact = session.get("contact")
    if not contact:
        return redirect(url_for("register"))

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        device = request.form["device"]

        users = {
        "jai": {
        "password": "1234",
        "device": "Jai Laptop"
        }
}


        pending_users.pop(contact)
        session.pop("contact")

        return redirect(url_for("login"))

    return render_template("create_credentials.html")

# -------------------------
# Login
# -------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/")

        return "Invalid username or password"

    return render_template("login.html")


# ----------------------
# REgister page
# -----------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        device = request.form["device"]

        conn = get_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password, device) VALUES (?, ?, ?)",
                (username, password, device)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists"

        conn.close()
        return redirect("/login")

    return render_template("register.html")



# -------------------------
# Dashboard
# -------------------------
@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", user=session["user"])

# -------------------------
# Add Log (Device-based)
# -------------------------
@app.route("/add-log", methods=["POST"])
def add_log():
    data = request.get_json()

    if not data:
        return jsonify({"error": "No JSON received"}), 400

    username = data.get("user")
    application = data.get("application")
    level = data.get("level")
    message = data.get("message")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE username=?", (username,))
    user = cursor.fetchone()

    if not user:
        conn.close()
        return jsonify({"error": "Unauthorized user"}), 401

    cursor.execute("""
        INSERT INTO logs (timestamp, application, level, message, user_id)
        VALUES (?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        application,
        level,
        message,
        user["id"]
    ))

    conn.commit()
    conn.close()

    return jsonify({"status": "Log stored"}), 201



# -------------------------
# Get Logs (STRICT PRIVACY)
# -------------------------
@app.route("/get-logs")
def get_logs():
    user = session.get("user")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT timestamp, application, level, message
        FROM logs
        JOIN users ON logs.user_id = users.id
        WHERE users.username = ?
        ORDER BY timestamp DESC
        LIMIT 100
    """, (user,))

    logs = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify(logs)


# -------------------------
# Logout
# -------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
