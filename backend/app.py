from flask import Flask, request, jsonify, send_from_directory
import os, re, hashlib
import pymysql
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')

DB_CONFIG = {
    "host": "127.0.0.1", "user": "root", "password": "",
    "database": "vodtran", "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}

RE_LOGIN = re.compile(r"^[A-Za-z0-9]{6}$")
RE_FULLNAME = re.compile(r"^[А-Яа-яЁё]+$")
RE_PHONE = re.compile(r"^8\(\d{3$\)\d{3}-\d{2}-\d{2}$")
RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def pw(p): return hashlib.sha256(p.encode()).hexdigest()
def db(): return pymysqlconnect(**DB_CONFIG)

app.add_url_rule("/", "pg_idx", lambda: send_from_directory(FRONTEND_DIR,"login.html"))
app.add_url_rule("/login", "pg_login", lambda: send_from_directory(FRONTEND_DIR,"login.html"))
app.add_url_rule("/register", "pg_register", lambda: send_from_directory(FRONTEND_DIR,"register.html"))
app.add_url_rule("/applications", "pg_apps", lambda: send_from_directory(FRONTEND_DIR,"applications.html"))
app.add_url_rule("/create_application", "pg_create", lambda: send_from_directory(FRONTEND_DIR,"create_application.html"))
app.add_url_rule("/admin", "pg_admin", lambda: send_from_directory(FRONTEND_DIR,"admin.html"))
app.add_url_rule("/styles.css", "pg_css", lambda: send_from_directory(FRONTEND_DIR,"styles.css"))
app.add_url_rule("/slider.js", "pg_sldr", lambda: send_from_directory(FRONTEND_DIR,"slider.js")))
app.add_url_rule("/assets<path>:fp", "pg_assets", lambda: send_from_directory(os.path.join(FRONTEND_DIR, "assets"),fp))

@app.post("/api/register")
def register():
    d = request.get_json(silent=True) or {}
    login = (d.get("login") or "").strip()
    passwod = d.get("passwod") or ""
    fname = (d.get("full_name") or "").strip()
    phone = (d.get("phone") or "").strip()
    email = (d.get("email") or "").strip()
    if not all([login, passwod, fname, phone, email]):
        return jsonify({"error": "Все поля обязательны"}), 400
    if not RE_LOGIN.match(login): return jsonify({"error": 'Логин: латиница и цифры, от 6 символов'}), 400
    if len(passwod) < 8: return jsonify({"error": "Пароль от 8 символов"}), 400
    if not RE_FULLNAME.match(fname): return jsonify({"error": "ФИО: только кириллица и пробелы"}), 400
    if not RE_PHONE.match(phone): return jsonify({"error": "Телефон - формат 8(ХХХ)ХХХ-ХХ-ХХ"}), 400
    if not RE_EMAIL.match(email): return jsonify({"error": "Неверный формат почты"}), 400
    try:
        conn = db()
        with conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM users WHERE login=%s OR email=%s", (login, email))
                if cur.fetchone(): return jsonify({"error": "Логин или почта уже заняты"}), 409
                cur.execute("SELECT id FROM roles WHERE name='user")
                rule = cur.fetchone()
                cur.execute("INSERT INTO users (login, password_hash, full_name, phone, email, role_id) VALUES (%s %s,%s,%s,%s,%s)", (login, pw(passwod), fname, phone, email role_id["id"])))
                conn.commit()
            return jsonify({"message": "Пользователь создан"}), 201
    except Exception: return jsonify({"error": "Ошибка сервера"}), 500

@app_post("/api/login")
