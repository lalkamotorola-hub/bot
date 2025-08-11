# database.py
import sqlite3
import threading
import os

DB = "chat_ru.db"
lock = threading.Lock()

def init_db():
    with lock:
        conn = sqlite3.connect(DB)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                role TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id INTEGER PRIMARY KEY,
                model_choice TEXT DEFAULT 'gemini'
            )
        """)
        conn.commit()
        conn.close()

def save_message(user_id, role, content):
    with lock:
        conn = sqlite3.connect(DB)
        conn.execute("INSERT INTO chats (user_id, role, content) VALUES (?, ?, ?)",
                     (user_id, role, content))
        conn.commit()
        conn.close()

def get_history(user_id, limit=10):
    with lock:
        conn = sqlite3.connect(DB)
        cur = conn.execute("""
            SELECT role, content FROM chats
            WHERE user_id = ?
            ORDER BY timestamp DESC LIMIT ?
        """, (user_id, limit))
        rows = [{"role": r, "content": c} for r, c in reversed(cur.fetchall())]
        conn.close()
        return rows

def clear_history(user_id):
    with lock:
        conn = sqlite3.connect(DB)
        conn.execute("DELETE FROM chats WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()

# Новые функции для выбора модели
def set_user_model_choice(user_id, model):
    with lock:
        conn = sqlite3.connect(DB)
        conn.execute("""
            INSERT OR REPLACE INTO user_preferences (user_id, model_choice)
            VALUES (?, ?)
        """, (user_id, model))
        conn.commit()
        conn.close()

def get_user_model_choice(user_id):
    with lock:
        conn = sqlite3.connect(DB)
        cur = conn.execute("""
            SELECT model_choice FROM user_preferences
            WHERE user_id = ?
        """, (user_id,))
        row = cur.fetchone()
        conn.close()
        return row[0] if row else "gemini"  # по умолчанию Gemini