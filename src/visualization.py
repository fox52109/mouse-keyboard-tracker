# src/visualization.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from src.database import get_connection
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT

def get_session_stats():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT 
            session_id,
            MIN(datetime(ts, 'unixepoch', 'localtime')) AS start_time,
            MAX(datetime(ts, 'unixepoch', 'localtime')) AS end_time,
            COUNT(*) AS total_events,
            SUM(CASE WHEN event_type LIKE 'mouse_%' THEN 1 ELSE 0 END) AS mouse_events,
            SUM(CASE WHEN event_type LIKE 'key_%' THEN 1 ELSE 0 END) AS keyboard_events
        FROM events
        GROUP BY session_id
        ORDER BY start_time DESC
    """, conn)
    conn.close()
    return df

def get_top_keys(top_n=20, from_ts=None, to_ts=None):
    query = """
        SELECT 
            key,
            COUNT(*) AS count,
            SUM(CASE WHEN event_type = 'key_press' THEN 1 ELSE 0 END) AS presses,
            SUM(CASE WHEN event_type = 'key_release' THEN 1 ELSE 0 END) AS releases
        FROM events
        WHERE event_type IN ('key_press', 'key_release') AND key IS NOT NULL
    """
    params = []
    if from_ts is not None:
        query += " AND ts >= ?"
        params.append(from_ts)
    if to_ts is not None:
        query += " AND ts <= ?"
        params.append(to_ts)
    query += " GROUP BY key ORDER BY count DESC LIMIT ?"
    params.append(top_n)

    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def plot_mouse_heatmap(session_id=None, from_ts=None, to_ts=None):
    query = "SELECT x, y FROM events WHERE event_type = 'mouse_move'"
    params = []
    if session_id:
        query += " AND session_id = ?"
        params.append(session_id)
    if from_ts is not None:
        query += " AND ts >= ?"
        params.append(from_ts)
    if to_ts is not None:
        query += " AND ts <= ?"
        params.append(to_ts)

    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    if df.empty:
        print("Нет данных для построения.")
        return

    plt.figure(figsize=(12, 8))
    sns.kdeplot(x=df["x"], y=SCREEN_HEIGHT - df["y"], fill=True, cmap="inferno", levels=60, thresh=0.05, cbar=True)
    plt.xlim(0, SCREEN_WIDTH)
    plt.ylim(0, SCREEN_HEIGHT)
    plt.gca().invert_yaxis()
    plt.title("Тепловая карта движения мыши" + (f" — сессия {session_id}" if session_id else "") +
              (f" ({from_ts}–{to_ts})" if from_ts or to_ts else ""))
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_top_keys(df_keys):
    if df_keys.empty:
        return
    plt.figure(figsize=(12, 6))
    sns.barplot(data=df_keys, x="count", y="key", hue="key", palette="viridis", legend=False)
    plt.title("Самые часто нажимаемые клавиши")
    plt.xlabel("Количество событий")
    plt.ylabel("Клавиша")
    plt.tight_layout()
    plt.show()