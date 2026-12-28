# it-class

Веб-проект на Python (Flask), размещаемый под веб-сервером Apache (mod_wsgi) в Docker.

## Требования

- Для локального запуска: Python 3.11+ (проверено на 3.11.9)
- Для запуска в контейнере: Docker с Docker Compose

## Структура проекта

```text
app/
  __init__.py          # фабрика приложения create_app() и маршруты
  templates/index.html # HTML-шаблоны
  static/css/          # статические файлы (CSS)
wsgi.py                # WSGI-точка входа для Apache mod_wsgi (переменная application)
main.py                # локальный запуск Flask-сервера для разработки
Dockerfile             # образ: Python 3.11 + Apache 2.4 + mod_wsgi
docker/apache.conf     # конфигурация виртуального хоста Apache
docker-compose.yml     # запуск контейнера
requirements.txt       # зависимости Python
```

## Локальный запуск (разработка)

Виртуальное окружение `.venv` уже создано в корне проекта. Если его нужно пересоздать:

```powershell
python -m venv .venv
```

Активируйте окружение и установите зависимости:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Если PowerShell блокирует запуск скрипта активации:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Запуск:

```powershell
.\.venv\Scripts\python.exe main.py
```

Сайт будет доступен по адресу http://127.0.0.1:5000 (проверка состояния — http://127.0.0.1:5000/health).

## Запуск в Docker (Apache + mod_wsgi)

Сборка образа и запуск:

```powershell
docker compose up -d --build
```

Сайт будет доступен по адресу http://localhost:8080. Внутри контейнера Apache слушает порт 80.

- Изменить внешний порт: задайте переменную `APP_PORT`, например `$env:APP_PORT=80; docker compose up -d`.
- Логи: `docker compose logs -f web`
- Статус и healthcheck (`/health`): `docker compose ps`
- Остановка: `docker compose down`

После изменения кода, шаблонов или статических файлов образ нужно пересобрать (`docker compose up -d --build`), так как файлы копируются в образ, а не монтируются томом.

## Зависимости

Все Python-зависимости фиксируются в `requirements.txt`. После добавления или изменения пакетов обновляйте этот файл. `mod_wsgi` в `requirements.txt` не входит: он собирается и устанавливается в Docker-образе (см. `Dockerfile`).
