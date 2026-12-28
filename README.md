# it-class

Веб-проект на Python (Flask), размещаемый под веб-сервером Apache (mod_wsgi) в Docker с авторизацией пользователей средствами Apache (HTTP Basic Auth).

На главной странице — заголовок и сетка 3×3 с кнопками. Каждая кнопка запускает свой bash-скрипт на сервере, а результат выводится во всплывающем окне.

## Требования

- Для локального запуска: Python 3.11+ (проверено на 3.11.9) и bash (на Windows — Git Bash; путь можно задать переменной `BASH_BIN`)
- Для запуска в контейнере: Docker с Docker Compose

## Структура проекта

```text
app/
  __init__.py             # фабрика create_app(), маршруты /, /health, /api/run/<id>
  script_catalog.py       # список 9 скриптов (id, название, файл)
  templates/index.html    # страница с сеткой 3×3 и модальным окном вывода
  static/css/style.css    # стили страницы и сетки
  static/js/app.js        # запуск скрипта по кнопке и показ вывода
scripts/                  # 9 bash-скриптов (01_hello.sh ... 09_json_output.sh)
wsgi.py                   # WSGI-точка входа для Apache mod_wsgi (переменная application)
main.py                   # локальный запуск Flask-сервера для разработки
docker/apache.conf        # виртуальный хост Apache + Basic Auth
docker/entrypoint.sh      # генерация .htpasswd из переменных окружения при старте
docker/healthcheck.py     # healthcheck контейнера с Basic Auth
Dockerfile                # образ: Python 3.11 + Apache 2.4 + mod_wsgi
docker-compose.yml        # запуск контейнера
requirements.txt          # зависимости Python
.env.example              # пример переменных окружения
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

Сайт будет доступен по адресу http://127.0.0.1:5000. В локальном режиме разработки авторизация Apache не действует — она включается только в Docker-контейнере под Apache.

## Запуск в Docker (Apache + mod_wsgi + авторизация)

Сборка образа и запуск:

```powershell
docker compose up -d --build
```

Сайт будет доступен по адресу http://localhost:8080. Внутри контейнера Apache слушает порт 80.

### Авторизация

Доступ ко всем страницам, статике и API закрыт HTTP Basic Auth Apache (`AuthUserFile /etc/apache2/.htpasswd`). Файл `.htpasswd` создаётся при старте контейнера из переменных окружения.

По умолчанию (если переменные не заданы):

- логин: `admin`
- пароль: `changeme`

Чтобы задать свои данные, скопируйте `.env.example` в `.env` и измените значения, затем пересоздайте контейнер:

```powershell
Copy-Item .env.example .env
# отредактируйте .env: APP_PORT, BASIC_AUTH_USER, BASIC_AUTH_PASSWORD
docker compose up -d --build
```

Файл `.env` добавлен в `.gitignore`. Для реального сайта используйте HTTPS, так как Basic Auth передаёт пароль в Base64.

### Полезные команды

- Изменить внешний порт: переменная `APP_PORT` в `.env` или `$env:APP_PORT=80; docker compose up -d`.
- Логи: `docker compose logs -f web`
- Статус и healthcheck (`/health`): `docker compose ps`
- Остановка: `docker compose down`

После изменения кода, шаблонов, статики или скриптов образ нужно пересобрать (`docker compose up -d --build`), так как файлы копируются в образ, а не монтируются томом.

## Скрипты

Сетка 3×3 формируется из списка `SCRIPTS` в `app/script_catalog.py` (9 элементов). Кнопка отправляет `POST /api/run/<id>`, backend запускает соответствующий `.sh`-файл из `scripts/` через `bash` (таймаут 10 с) и возвращает JSON с полем `output`, который показывается в модальном окне.

Чтобы изменить поведение кнопки, отредактируйте соответствующий файл в `scripts/` (или укажите другой файл и название в `app/script_catalog.py`). Скрипты должны быть в кодировке UTF-8 и с переводами строк LF. В Docker bash устанавливается в образ; при локальном запуске на Windows backend сам находит Git Bash, либо используйте переменную `BASH_BIN` с полным путём к `bash.exe`.

## Зависимости

Все Python-зависимости приложения фиксируются в `requirements.txt`. После добавления или изменения пакетов обновляйте этот файл. `mod_wsgi` в `requirements.txt` не входит: он собирается и устанавливается в Docker-образе (см. `Dockerfile`).
