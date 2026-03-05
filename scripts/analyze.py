# scripts/analyze.py
import sys
from datetime import datetime
from pathlib import Path
from src.config import DB_PATH
from src.visualization import get_session_stats, get_top_keys, plot_mouse_heatmap, plot_top_keys
from src.database import get_connection, export_to_csv

def print_session_stats(df):
    if df.empty:
        print("Нет данных.")
        return
    print("\nСессии:")
    print(df.to_string(index=False))
    print(f"Всего событий: {df['total_events'].sum()}")

def show_top_keys(top_n=20, from_ts=None, to_ts=None):
    df = get_top_keys(top_n, from_ts, to_ts)
    if not df.empty:
        print("\nТоп клавиш" + (f" ({from_ts}–{to_ts})" if from_ts or to_ts else "") + ":")
        print(df.to_string(index=False))
        plot_top_keys(df)
    else:
        print("Нет данных за период.")

def get_time_input(prompt, default=None):
    value = input(prompt).strip()
    if not value:
        return default
    try:
        dt = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
        return dt.timestamp()
    except ValueError:
        print("Неверный формат! Используйте YYYY-MM-DD HH:MM:SS")
        return None  # чтобы не сломать, но пропустить

def main():
    if not Path(DB_PATH).exists():
        print("База не найдена. Запустите record.py")
        sys.exit(1)

    while True:
        print("\nДействие:")
        print("1 — статистика сессий")
        print("2 — топ клавиш (все)")
        print("3 — heatmap мыши (все)")
        print("4 — heatmap мыши (последняя сессия)")
        print("5 — топ клавиш за период")
        print("6 — heatmap мыши за период")
        print("7 — экспорт в CSV")
        print("0 — выход")
        choice = input("→ ").strip()

        if choice == "1":
            df = get_session_stats()
            print_session_stats(df)
        elif choice == "2":
            show_top_keys()
        elif choice == "3":
            plot_mouse_heatmap()
        elif choice == "4":
            conn = get_connection()
            last = conn.execute("SELECT session_id FROM events ORDER BY ts DESC LIMIT 1").fetchone()
            conn.close()
            if last:
                plot_mouse_heatmap(last["session_id"])
        elif choice == "5":
            from_ts = get_time_input("From (YYYY-MM-DD HH:MM:SS) или Enter: ", None)
            to_ts = get_time_input("To (YYYY-MM-DD HH:MM:SS) или Enter: ", None)
            if from_ts is not None or to_ts is not None:  # если хоть один указан
                show_top_keys(from_ts=from_ts, to_ts=to_ts)
            else:
                print("Ничего не указано — используйте опцию 2.")
        elif choice == "6":
            from_ts = get_time_input("From (YYYY-MM-DD HH:MM:SS) или Enter: ", None)
            to_ts = get_time_input("To (YYYY-MM-DD HH:MM:SS) или Enter: ", None)
            if from_ts is not None or to_ts is not None:
                plot_mouse_heatmap(from_ts=from_ts, to_ts=to_ts)
            else:
                print("Ничего не указано — используйте опцию 3.")
        elif choice == "7":
            file_path = input("Путь к CSV (например, data/export.csv) или Enter для data/events.csv: ").strip()
            if not file_path:
                file_path = "../data/events.csv"
            from_ts = get_time_input("From (YYYY-MM-DD HH:MM:SS) или Enter: ", None)
            to_ts = get_time_input("To (YYYY-MM-DD HH:MM:SS) или Enter: ", None)
            session_id = input("Сессия ID (или Enter для всех): ").strip() or None
            export_to_csv(file_path, from_ts, to_ts, session_id)
        elif choice == "0":
            break


if __name__ == "__main__":
    import matplotlib.pyplot as plt
    import seaborn as sns
    plt.style.use("seaborn-v0_8-darkgrid")
    plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial']  # fallback на DejaVu Sans, который имеет больше глифов
    sns.set_palette("muted")
    main()