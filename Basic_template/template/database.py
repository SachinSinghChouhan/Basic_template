import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('chat_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_names (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            thread_id TEXT,
            name TEXT,
            query TEXT,
            timestamp INT
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized")
def save_name_to_db(user_id: str, thread_id: str, name: str, query: str):
    if name and name.lower() != 'unknown':
        conn = sqlite3.connect('chat_data.db')
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO user_names (user_id, thread_id, name, query, timestamp) VALUES (?, ?, ?, ?, ?)",
            (user_id, thread_id, name, query, timestamp)
        )
        conn.commit()
        conn.close()
        print(f"Saved name to database: {name}")
    else:
        print(f"Name not saved (value: '{name}')")
init_db()