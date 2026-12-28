from datetime import datetime

now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
print("Привет! Это вывод скрипта №1.")
print(f"Текущее время: {now}")
