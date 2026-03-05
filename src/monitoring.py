# src/monitoring.py
import psutil
import time
import logging
import os
import threading
from src.config import DB_PATH, MONITORING_ENABLED, MONITORING_INTERVAL

# Настройка логирования
logging.basicConfig(
    filename='../data/monitoring.log',
    level=logging.INFO,
    format='%(asctime)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    encoding='utf-8',
    filemode='a'
)


def get_process_metrics():
    """Собирает метрики текущего процесса (record.py)"""
    p = psutil.Process()

    # CPU в % (за последний интервал)
    cpu_percent = p.cpu_percent(interval=0.2)  # non-blocking после первого вызова

    # Память в MiB
    mem = p.memory_info()
    ram_mib = mem.rss / (1024 * 1024)  # Resident Set Size
    vms_mib = mem.vms / (1024 * 1024)  # Virtual Memory Size

    # Диск I/O
    io = p.io_counters()
    read_mb_sec = io.read_bytes / (1024 * 1024)
    write_mb_sec = io.write_bytes / (1024 * 1024)

    # Размер базы данных
    db_size_mb = os.path.getsize(DB_PATH) / (1024 * 1024) if os.path.exists(DB_PATH) else 0

    return {
        'cpu_percent': round(cpu_percent, 1),
        'ram_mib': round(ram_mib, 1),
        'vms_mib': round(vms_mib, 1),
        'disk_read_mb_sec': round(read_mb_sec, 2),
        'disk_write_mb_sec': round(write_mb_sec, 2),
        'db_size_mb': round(db_size_mb, 2)
    }


def monitoring_loop():
    """Бесконечный цикл мониторинга в отдельном потоке"""
    if not MONITORING_ENABLED:
        logging.info("Мониторинг отключён в конфиге")
        return

    logging.info("Мониторинг запущен (интервал: {} сек)".format(MONITORING_INTERVAL))

    # Первый вызов cpu_percent для калибровки (возвращает 0.0)
    psutil.Process().cpu_percent(interval=0.1)

    while True:
        try:
            metrics = get_process_metrics()
            log_line = (
                f"CPU: {metrics['cpu_percent']}% | "
                f"RAM: {metrics['ram_mib']} MiB (VMS: {metrics['vms_mib']} MiB) | "
                f"Disk R/W: {metrics['disk_read_mb_sec']}/{metrics['disk_write_mb_sec']} MiB/s | "
                f"DB size: {metrics['db_size_mb']} MiB"
            )
            logging.info(log_line)
        except Exception as e:
            logging.error(f"Ошибка мониторинга: {e}")

        time.sleep(MONITORING_INTERVAL)


def start_monitoring():
    """Запускает мониторинг в фоновом потоке"""
    if MONITORING_ENABLED:
        thread = threading.Thread(target=monitoring_loop, daemon=True)
        thread.start()
        print("Мониторинг производительности запущен (см. data/monitoring.log)")