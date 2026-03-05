# src/database.py
import sqlite3
from src.config import DB_PATH

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        ts          REAL NOT NULL,
        event_type  TEXT NOT NULL,
        button      TEXT,
        x           INTEGER,
        y           INTEGER,
        key         TEXT,
        session_id  TEXT
    )
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_ts ON events(ts)")
    conn.commit()
    conn.close()

def insert_events(events):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.executemany(
            "INSERT INTO events (ts, event_type, button, x, y, key, session_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
            events
        )
        conn.commit()
    except Exception as e:
        print("Ошибка записи:", e)
    finally:
        conn.close()

import pandas as pd

def export_to_csv(file_path, from_ts=None, to_ts=None, session_id=None):
    query = "SELECT * FROM events"
    params = []
    conditions = []
    if from_ts is not None:
        conditions.append("ts >= ?")
        params.append(from_ts)
    if to_ts is not None:
        conditions.append("ts <= ?")
        params.append(to_ts)
    if session_id:
        conditions.append("session_id = ?")
        params.append(session_id)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY ts"

    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    if df.empty:
        print("Нет данных для экспорта.")
        return

    df.to_csv(file_path, index=False, encoding='utf-8-sig')  # utf-8-sig для Excel-совместимости
    print(f"Экспорт завершён: {file_path} ({len(df)} строк)")