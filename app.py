from flask import Flask, render_template, request, redirect, url_for, flash, session
import json, os, smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = "asror_secret_key"

DATA_FILE = "users.json"

# Fayl yo‘q bo‘lsa, yaratamiz
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([{"email": "test@example.com", "password": "12345"}], f)

def load_users():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(DATA_FILE, "w") as f:
        json.dump(users, f, indent=4)

# 🔹 Bosh sahifa (faqat login bo‘lganlar kiradi)
@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", user=session["user"])

# 🔹 Kirish sahifasi
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        users = load_users()
        for user in users:
            if user["email"] == email and user["password"] == password:
                session["user"] = user
                flash("Xush kelibsiz!", "success")
                return redirect(url_for("index"))
        flash("Email yoki parol noto‘g‘ri!", "error")

    return render_template("login.html")

# 🔹 Chiqish (logout)
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# 🔹 Parolni unutdingizmi?
@app.route("/forgot", methods=["POST"])
def forgot():
    email = request.form["email"]
    users = load_users()
    for user in users:
        if user["email"] == email:
            # Email orqali parol yuborish
            send_email(email, "Parolingiz", f"Sizning parolingiz: {user['password']}")
            flash("Parolingiz email manzilingizga yuborildi!", "info")
            return redirect(url_for("login"))
    flash("Bunday email topilmadi!", "error")
    return redirect(url_for("login"))

# 🔹 Email yuborish funksiyasi
def send_email(to_email, subject, body):
    sender_email = "your_email@gmail.com"  # Gmail manziling
    sender_password = "your_app_password"  # Gmail "App Password"
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
    except Exception as e:
        print("Email yuborishda xato:", e)

# 🔹 Flask serverni ishga tushiramiz
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

