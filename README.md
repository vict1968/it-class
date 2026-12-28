# it-class

Учебный проект на Python.

## Требования

- Python 3.11+ (проверено на 3.11.9)

## Установка

Виртуальное окружение `.venv` уже создано в корне проекта. Если его нужно пересоздать:

```powershell
python -m venv .venv
```

Активируйте окружение и установите зависимости:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Если PowerShell блокирует запуск скрипта активации, выполните:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

## Запуск

```powershell
.\.venv\Scripts\python.exe main.py
```

Или после активации окружения:

```powershell
python main.py
```

Ожидаемый вывод:

```text
Hello, world!
```
