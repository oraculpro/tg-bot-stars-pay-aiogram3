import sqlite3

DB_NAME = "users.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                chat_id INTEGER PRIMARY KEY,
                balance INTEGER DEFAULT 10
            )
        ''')

def register_user(chat_id: int):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute('INSERT OR IGNORE INTO users (chat_id) VALUES (?)', (chat_id,))

def update_balance(chat_id: int, bananas: int):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute('UPDATE users SET balance = balance + ? WHERE chat_id = ?', (bananas, chat_id))

def get_balance(chat_id: int) -> int:
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute('SELECT balance FROM users WHERE chat_id = ?', (chat_id,))
        row = cursor.fetchone()
        return row[0] if row else 0
