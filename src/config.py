# src/config.py
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # корень проекта

DB_PATH = os.path.join(BASE_DIR, "data", "events.db")
BATCH_SIZE = 200
RECORD_MOUSE_MOVE = True
MOUSE_MOVE_SAMPLE_RATE = 0.05  # сек
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
# Мониторинг
MONITORING_ENABLED = True          # True / False
MONITORING_INTERVAL = 10           # секунд между замерами