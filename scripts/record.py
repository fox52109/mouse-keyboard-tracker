# scripts/record.py
import sys
import signal
import time
from src.config import DB_PATH
from src.database import init_database
from src.listeners import create_listeners
from src.processor import flush_queue, get_session_id
from src.monitoring import start_monitoring

mouse_listener = None
keyboard_listener = None

def signal_handler(sig, frame):
    print("\nCtrl+C → завершение...")
    flush_queue()
    if mouse_listener:
        mouse_listener.stop()
    if keyboard_listener:
        keyboard_listener.stop()
    sys.exit(0)

if __name__ == "__main__":
    print("Запись ввода →", DB_PATH)
    print("Сессия:", get_session_id())
    print("Остановить: Esc или Ctrl+C\n")

    signal.signal(signal.SIGINT, signal_handler)
    init_database()

    start_monitoring()

    mouse_listener, keyboard_listener = create_listeners()
    mouse_listener.start()
    keyboard_listener.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        signal_handler(None, None)