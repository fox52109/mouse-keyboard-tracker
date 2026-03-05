# src/processor.py
import time
from datetime import datetime
from src.database import insert_events
from src.config import BATCH_SIZE

event_queue = []
SESSION_ID = datetime.now().strftime("%Y%m%d_%H%M%S")

def log_event(event_type, button=None, x=None, y=None, key=None):
    global event_queue
    now = time.time()
    event = (now, event_type, button, x, y, key, SESSION_ID)
    event_queue.append(event)
    if len(event_queue) >= BATCH_SIZE:
        flush_queue()

def flush_queue():
    global event_queue
    if event_queue:
        insert_events(event_queue)
        print(f"→ записано {len(event_queue)} событий")
        event_queue = []

def get_session_id():
    return SESSION_ID