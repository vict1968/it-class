from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
SCRIPT_TIMEOUT_SECONDS = 10
SCRIPT_MAX_OUTPUT_CHARS = 20_000

SCRIPTS = [
    {"id": "script-1", "title": "Приветствие", "file": "01_hello.sh"},
    {"id": "script-2", "title": "Числа Фибоначчи", "file": "02_fibonacci.sh"},
    {"id": "script-3", "title": "Факториал", "file": "03_factorial.sh"},
    {"id": "script-4", "title": "Таблица умножения", "file": "04_multiplication.sh"},
    {"id": "script-5", "title": "Простые числа", "file": "05_primes.sh"},
    {"id": "script-6", "title": "Информация о системе", "file": "06_system_info.sh"},
    {"id": "script-7", "title": "Версия Bash", "file": "07_bash_info.sh"},
    {"id": "script-8", "title": "Случайные числа", "file": "08_random_numbers.sh"},
    {"id": "script-9", "title": "Формат JSON", "file": "09_json_output.sh"},
]

SCRIPTS_BY_ID = {item["id"]: item for item in SCRIPTS}
