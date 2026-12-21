
import sqlite3
import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "research.db"
)

def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Research History Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS research_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            report TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Database created successfully!")
def save_research(user_id, topic, report):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO research_history (user_id, topic, report)
        VALUES (?, ?, ?)
    """, (user_id, topic, report))

    conn.commit()
    conn.close()


def get_user_research_history(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, topic, report, created_at
        FROM research_history
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))

    history = cursor.fetchall()
    conn.close()

    return history