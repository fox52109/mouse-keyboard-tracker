# src/listeners.py
from pynput import mouse, keyboard
import time
from src.processor import log_event  # будем вызывать отсюда

last_mouse_move_time = 0

def on_move(x, y):
    global last_mouse_move_time
    from src.config import RECORD_MOUSE_MOVE, MOUSE_MOVE_SAMPLE_RATE
    now = time.time()
    if not RECORD_MOUSE_MOVE or now - last_mouse_move_time < MOUSE_MOVE_SAMPLE_RATE:
        return
    last_mouse_move_time = now
    log_event("mouse_move", x=x, y=y)

def on_click(x, y, button, pressed):
    action = "pressed" if pressed else "released"
    log_event(f"mouse_click_{action}", button=str(button), x=x, y=y)

def on_scroll(x, y, dx, dy):
    log_event("mouse_scroll", x=x, y=y, key=f"dx={dx}, dy={dy}")

def on_press(key):
    if hasattr(key, 'char') and key.char:
        if ord(key.char) < 32:  # control char (0-31)
            k = f"Ctrl+{chr(ord(key.char) + 64)}"  # '\x03' → 'Ctrl+C'
        else:
            k = key.char
    else:
        k = str(key).replace("Key.", "")  # 'esc' → 'esc'
    log_event("key_press", key=k)

def on_release(key):
    if hasattr(key, 'char') and key.char:
        if ord(key.char) < 32:
            k = f"Ctrl+{chr(ord(key.char) + 64)}"
        else:
            k = key.char
    else:
        k = str(key).replace("Key.", "")
    log_event("key_release", key=k)
    if key == keyboard.Key.esc:
        return False

def create_listeners():
    mouse_listener = mouse.Listener(on_move=on_move, on_click=on_click, on_scroll=on_scroll)
    keyboard_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    return mouse_listener, keyboard_listener