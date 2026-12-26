
import sqlite3
from datetime import datetime

DB_FILE = "query_history.db"


def create_history_table():

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS query_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            generated_sql TEXT NOT NULL,
            executed_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_query(question, generated_sql):

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO query_history
        (question, generated_sql, executed_at)
        VALUES (?, ?, ?)
    """, (
        question,
        generated_sql,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_query_history():

    conn = sqlite3.connect(DB_FILE)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, question, generated_sql, executed_at
        FROM query_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return records
