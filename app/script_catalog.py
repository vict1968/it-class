from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
SCRIPT_TIMEOUT_SECONDS = 10

SCRIPTS = [
    {"id": "script-1", "title": "Приветствие", "file": "01_hello.py"},
    {"id": "script-2", "title": "Числа Фибоначчи", "file": "02_fibonacci.py"},
    {"id": "script-3", "title": "Факториал", "file": "03_factorial.py"},
    {"id": "script-4", "title": "Таблица умножения", "file": "04_multiplication.py"},
    {"id": "script-5", "title": "Простые числа", "file": "05_primes.py"},
    {"id": "script-6", "title": "Информация о системе", "file": "06_system_info.py"},
    {"id": "script-7", "title": "Версия Python", "file": "07_python_info.py"},
    {"id": "script-8", "title": "Случайные числа", "file": "08_random_numbers.py"},
    {"id": "script-9", "title": "Формат JSON", "file": "09_json_output.py"},
]

SCRIPTS_BY_ID = {item["id"]: item for item in SCRIPTS}
