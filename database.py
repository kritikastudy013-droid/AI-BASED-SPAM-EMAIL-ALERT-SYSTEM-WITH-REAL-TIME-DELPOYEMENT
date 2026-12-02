import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "spam_alert.db"


def get_conn():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        created_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS detections(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        email_text TEXT,
        sender TEXT,
        prediction TEXT,
        risk_score REAL,
        phishing INTEGER,
        urls TEXT,
        detected_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS blacklist(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item TEXT UNIQUE,
        type TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS whitelist(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item TEXT UNIQUE,
        type TEXT)""")
    conn.commit()
    conn.close()


def hash_password(pwd):
    return hashlib.sha256(str(pwd).encode()).hexdigest()


def register_user(username, email, password):
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users(username,email,password,role,created_at) VALUES(?,?,?,?,?)",
                  (username.strip(), email.strip(), hash_password(password), "user",
                   datetime.now().isoformat()))
        conn.commit()
        return True, "Registration successful!"
    except sqlite3.IntegrityError:
        return False, "Username or email already exists!"
    finally:
        conn.close()


def login_user(username_or_email, password):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""SELECT id,username,role FROM users
                 WHERE (username=? OR email=?) AND password=?""",
              (str(username_or_email).strip(), str(username_or_email).strip(),
               hash_password(password)))
    row = c.fetchone()
    conn.close()
    if row:
        return True, {"id": row[0], "username": row[1], "role": row[2]}
    return False, None


def get_user_by_email(email):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id,username FROM users WHERE email=?", (email,))
    row = c.fetchone()
    conn.close()
    return row


def update_password(email, new_password):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE users SET password=? WHERE email=?",
              (hash_password(new_password), email))
    conn.commit()
    conn.close()


def pd_read(query):
    import pandas as pd
    conn = get_conn()
    df = pd.read_sql(query, conn)
    conn.close()
    return df


def get_all_users():
    return pd_read("SELECT id,username,email,role,created_at FROM users")


def save_detection(user_id, email_text, sender, prediction, risk_score, phishing, urls):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""INSERT INTO detections(user_id,email_text,sender,prediction,
                 risk_score,phishing,urls,detected_at) VALUES(?,?,?,?,?,?,?,?)""",
              (user_id, email_text[:2000], sender, prediction, risk_score,
               phishing, urls, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_history(user_id):
    return pd_read(f"SELECT * FROM detections WHERE user_id={user_id} ORDER BY id DESC")


def update_detection(did, prediction):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE detections SET prediction=? WHERE id=?", (prediction, did))
    conn.commit()
    conn.close()


def delete_detection(did):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM detections WHERE id=?", (did,))
    conn.commit()
    conn.close()


def add_list(table, user_id, item, ltype):
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute(f"INSERT INTO {table}(user_id,item,type) VALUES(?,?,?)",
                  (user_id, item, ltype))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def remove_list(table, item_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
    conn.commit()
    conn.close()


def get_list(table, user_id):
    return pd_read(f"SELECT * FROM {table} WHERE user_id={user_id}")