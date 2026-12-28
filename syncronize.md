# Как продолжить работу над проектом на другом компьютере

Все файлы проекта (`Dockerfile`, `docker-compose.yml`, `requirements.txt`, `scripts/`, `AGENTS.md`) хранятся в GitHub-репозитории. Не хранятся в репозитории только `.venv` и `.env` — их нужно создать заново.

## 1. Клонировать репозиторий

```powershell
git clone https://github.com/vict1968/it-class.git
cd it-class
```

## 2. Установить необходимое

- Git
- Python 3.11+
- Docker Desktop (Windows/macOS) или Docker + Compose plugin (Linux)
- bash: на Linux/macOS уже есть; на Windows — Git Bash (идёт вместе с Git)

## 3. Запуск в Docker (основной вариант)

```powershell
Copy-Item .env.example .env
# при желании отредактируйте .env: логин, пароль, порт
docker compose up -d --build
```

Сайт будет доступен по адресу http://localhost:8080.  
Доступ по умолчанию: `admin` / `changeme` (или значения из `.env`).

## 4. Локальный запуск для разработки (опционально)

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Сайт: http://127.0.0.1:5000. Локальный сервер запускается без Apache-авторизации.

## 5. Работа с изменениями

```powershell
git pull
# внести изменения
git add -A
git commit -m "Описание изменений"
git push
```

Для `git push` на новом компьютере понадобится авторизация GitHub (токен или вход через Git Credential Manager / SSH-ключ).

При добавлении зависимостей обновляйте `requirements.txt`. После изменения кода, шаблонов, статики или скриптов пересобирайте образ:

```powershell
docker compose up -d --build
```

При открытии проекта в OpenCode он сам прочитает `AGENTS.md` из репозитория — там описаны команды и особенности проекта (Apache Basic Auth, Bash-скрипты, пересборка Docker).
