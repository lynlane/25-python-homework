
from flask import Flask, render_template, request, redirect, session
import sqlite3, os, random, string
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)
app.secret_key = "replace_this_secret_key"

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "users.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        email TEXT,
        phone TEXT
    );
    ''')
    conn.commit()
    conn.close()

def generate_captcha():
    text = "".join(random.choices(string.ascii_letters + string.digits, k=4))
    session["captcha"] = text

    img = Image.new("RGB", (100, 40), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    draw.text((10, 10), text, font=font, fill=(0, 0, 0))

    path = os.path.join("static", "captcha", "captcha.png")
    img.save(path)
    return path

@app.route("/")
def index():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]
        cap = request.form["captcha"]
        error = None

        if cap.lower() != session.get("captcha", "").lower():
            error = "captcha_error"
            generate_captcha()  # 重新生成验证码
            return render_template("login.html", error=error, username=user)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        data = c.fetchone()
        conn.close()

        if data:
            return render_template("success_login.html")
        else:
            error = "auth_error"
            return render_template("login.html", error=error, username=user)

    generate_captcha()
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]
        email = request.form["email"]
        phone = request.form["phone"]
        cap = request.form["captcha"]
        error = None

        if cap.lower() != session.get("captcha", "").lower():
            error = "captcha_error"
            generate_captcha()  # 重新生成验证码
            return render_template("register.html", error=error, username=user, email=email, phone=phone)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password, email, phone) VALUES (?, ?, ?, ?)",
                      (user, pwd, email, phone))
            conn.commit()
        except:
            error = "user_exists_error"
            return render_template("register.html", error=error, username=user, email=email, phone=phone)
        finally:
            conn.close()

        return render_template("success_register.html")

    generate_captcha()
    return render_template("register.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
