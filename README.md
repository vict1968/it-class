# it-class

Веб-проект на Python (Flask), размещаемый под веб-сервером Apache (mod_wsgi) в Docker с авторизацией пользователей средствами Apache (HTTP Basic Auth). Доступ по умолчанию защищён HTTPS (TLS-терминация на Apache), чтобы логин и пароль Basic Auth не передавались в открытом виде.

На главной странице — заголовок «КОМПЬЮТЕРНЫЕ КЛАССЫ 1173» и компактный список корпусов (УК1–УК6): подзаголовок корпуса и кнопки-аудитории расположены в одной строке. Нажатие на кнопку с номером открывает страницу «СОСТОЯНИЕ КЛАССА {номер}», где слева 3/4 окна занимает дашборд Zabbix в режиме киоска (вход как `guest` с редиректом на `dashboardid=419&kiosk=1`), справа 1/4 — вертикальный список из 9 кнопок. Каждая кнопка запускает свой bash-скрипт на сервере, результат показывается во всплывающем окне вывода; страница класса автоматически обновляется каждую минуту. В левом верхнем углу всех страниц есть кнопка «НА ГЛАВНУЮ».

### Страницы

- `/` — главная «КОМПЬЮТЕРНЫЕ КЛАССЫ 1173»: корпуса УК1–УК6 и кнопки классов (УК1: 101, 104, 211, 302, 311; УК2: без кнопок; УК3: 111, 104, 302, 345; УК4: 110; УК5: 107, 104, 211, 302; УК6: 102).
- `/class/<корпус>/<номер>` — страница «СОСТОЯНИЕ КЛАССА <номер>» с дашбордом Zabbix, кнопками скриптов и модальным окном вывода. Номер корпуса (1–6) и номер кабинета передаются как целые числа (например, `/class/3/104`); шаблон получает их переменными `building` и `room` (int) и выводит в `data-building` / `data-room`. Неизвестная пара корпус-кабинет возвращает 404.

## Требования

- Для локального запуска: Python 3.11+ (проверено на 3.11.9) и bash (на Windows — Git Bash; путь можно задать переменной `BASH_BIN`)
- Для запуска в контейнере: Docker с Docker Compose

## Структура проекта

```text
app/
  __init__.py             # фабрика create_app(), маршруты /, /class/<корпус>/<номер>, /health, /api/run/<id>
  classroom_catalog.py    # название сайта и структура корпусов (номера корпусов и кабинетов — int)
  script_catalog.py       # список 9 скриптов (id, название, файл), таймаут и лимит вывода
  templates/base.html     # общий каркас: кнопка «НА ГЛАВНУЮ» в левом верхнем углу и заголовок
  templates/index.html    # главная «КОМПЬЮТЕРНЫЕ КЛАССЫ 1173»: корпуса и кнопки классов
  templates/classroom.html # «СОСТОЯНИЕ КЛАССА <номер>»: Zabbix слева (3/4), кнопки справа (1/4), модальное окно
  static/css/style.css    # стили главной, страницы класса, дашборда, кнопок и модального окна
  static/js/app.js        # запуск скрипта по кнопке, показ вывода в модальном окне и автообновление раз в минуту
scripts/                  # 9 bash-скриптов (01_hello.sh ... 09_json_output.sh)
tests/test_app.py         # автотесты (pytest)
wsgi.py                   # WSGI-точка входа для Apache mod_wsgi (переменная application)
main.py                   # локальный запуск Flask-сервера для разработки
docker/apache.conf        # HTTP-виртуальный хост Apache (порт 80)
docker/apache-ssl.conf    # HTTPS-виртуальный хост Apache (порт 443, TLS)
docker/wsgi.conf          # WSGIDaemonProcess и Basic Auth для каталогов /app и /app/app/static
docker/entrypoint.sh      # генерация .htpasswd, TLS-сертификата и редиректа HTTP→HTTPS
docker/healthcheck.py     # healthcheck контейнера с Basic Auth (HTTP или HTTPS)
Dockerfile                # образ: Python 3.11 + Apache 2.4 + mod_wsgi + OpenSSL
docker-compose.yml        # запуск контейнера (HTTP 8080 и HTTPS 8443)
requirements.txt          # зависимости Python (Flask и транзитивные пакеты зафиксированы)
requirements-dev.txt      # зависимости для разработки и CI (pytest, ruff)
pyproject.toml            # настройки pytest и ruff
.github/workflows/ci.yml  # CI: ruff check + pytest на каждый push/PR
.env.example              # пример переменных окружения
```

## Локальный запуск (разработка)

Виртуальное окружение `.venv` создаётся в корне проекта:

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

Сайт будет доступен по адресу http://127.0.0.1:5000. В локальном режиме разработки авторизация Apache и HTTPS не действуют — они включаются только в Docker-контейнере под Apache.

## Запуск в Docker (Apache + mod_wsgi + HTTPS + авторизация)

Сборка образа и запуск:

```powershell
docker compose up -d --build
```

Сайт будет доступен по адресу **https://localhost:8443**. Внутри контейнера Apache слушает порты 80 и 443. HTTP-порт http://localhost:8080 перенаправляет на HTTPS.

По умолчанию при первом старте контейнер сам генерирует самоподписанный сертификат (`localhost`) в `/etc/apache2/ssl/`, поэтому браузер покажет предупреждение о недоверенном сертификате — это ожидаемо для локального запуска. Для реального сайта смонтируйте настоящий сертификат (см. ниже).

### Авторизация и HTTPS

Доступ ко всем страницам, статике, API и `/health` закрыт HTTP Basic Auth Apache (`AuthUserFile /etc/apache2/.htpasswd`). Файл `.htpasswd` создаётся при старте контейнера из переменных окружения. Трафик с логином и паролем идёт по HTTPS; HTTP перенаправляется на HTTPS.

По умолчанию (если переменные не заданы):

- логин: `admin`
- пароль: `changeme`

Чтобы задать свои данные и параметры, скопируйте `.env.example` в `.env` и измените значения, затем пересоздайте контейнер:

```powershell
Copy-Item .env.example .env
# отредактируйте .env: APP_PORT, APP_HTTPS_PORT, BASIC_AUTH_USER, BASIC_AUTH_PASSWORD,
# TLS_SELF_SIGNED, HTTPS_REDIRECT
docker compose up -d --build
```

Переменные окружения:

- `APP_PORT` — внешний HTTP-порт (по умолчанию `8080`), обычно только для редиректа на HTTPS
- `APP_HTTPS_PORT` — внешний HTTPS-порт (по умолчанию `8443`)
- `BASIC_AUTH_USER`, `BASIC_AUTH_PASSWORD` — логин и пароль Basic Auth (по умолчанию `admin` / `changeme`)
- `TLS_SELF_SIGNED` — `true` (по умолчанию) разрешает сгенерировать самоподписанный сертификат, если свой не смонтирован; `false` отключает генерацию (без смонтированного сертификата HTTPS не включится, и контейнер продолжит работать только по HTTP)
- `HTTPS_REDIRECT` — `true` (по умолчанию) включает перенаправление HTTP → HTTPS; `false` оставляет HTTP-доступ
- `ZABBIX_UPSTREAM` — адрес Zabbix для встроенного дашборда (по умолчанию `http://192.168.218.72:8010`)

Файл `.env` добавлен в `.gitignore`.

#### Свой сертификат для продакшена

Положите сертификат и закрытый ключ в каталог `certs/` (например, `certs/fullchain.pem` и `certs/privkey.pem`) и создайте `docker-compose.override.yml`:

```yaml
services:
  web:
    volumes:
      - ./certs/fullchain.pem:/etc/apache2/ssl/server.crt:ro
      - ./certs/privkey.pem:/etc/apache2/ssl/server.key:ro
```

После `docker compose up -d --build` контейнер использует смонтированный сертификат вместо самоподписанного. Для продакшена также задайте `APP_HTTPS_PORT=443` (и при необходимости `APP_PORT=80`) в `.env`.

### Полезные команды

- Изменить внешние порты: переменные `APP_PORT` и `APP_HTTPS_PORT` в `.env` или `$env:APP_HTTPS_PORT=443; docker compose up -d`
- Логи: `docker compose logs -f web`
- Статус и healthcheck (`/health`): `docker compose ps`
- Остановка: `docker compose down`
- Проверка API (самоподписанный сертификат): `curl.exe -k -u admin:changeme -X POST -H "X-Requested-With: XMLHttpRequest" https://localhost:8443/api/run/script-1`

После изменения кода, шаблонов, статики или скриптов образ нужно пересобрать (`docker compose up -d --build`), так как файлы копируются в образ, а не монтируются томом.

## Доступ с другого компьютера

Контейнер публикует порты на всех сетевых интерфейсах (`0.0.0.0`), поэтому сайт доступен с других компьютеров в той же локальной сети (или через VPN).

1. Узнайте IP-адрес компьютера, на котором запущен Docker:

   ```powershell
   ipconfig
   # или только IPv4-адреса:
   Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } | Select-Object InterfaceAlias, IPAddress
   ```

   Например, для адреса `192.168.200.2`:

   - **HTTPS:** https://192.168.200.2:8443
   - **HTTP:** http://192.168.200.2:8080 — перенаправит на HTTPS

2. Войдите под логином и паролем Basic Auth (`admin` / `changeme` по умолчанию или значения из `.env`).

3. При использовании самоподписанного сертификата браузер покажет предупреждение — нужно принять исключение («Дополнительно» → «Перейти на сайт»). Для продакшена смонтируйте настоящий сертификат (см. раздел выше).

4. Если сайт не открывается с другого компьютера, разрешите входящие подключения в брандмауэре Windows (PowerShell от имени администратора):

   ```powershell
   New-NetFirewallRule -DisplayName "it-class HTTPS" -Direction Inbound -Protocol TCP -LocalPort 8443 -Action Allow
   New-NetFirewallRule -DisplayName "it-class HTTP" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow
   ```

Проверить доступность с самого хоста можно командой:

```powershell
curl.exe -k -u admin:changeme https://192.168.200.2:8443/health
```

Ожидаемый ответ: `{"status":"ok"}`.

## Дашборд Zabbix

В левой части страницы в `iframe` встроен дашборд Zabbix в режиме киоска. Вход выполняется как `guest` (`enter=guest`), а параметр `request` перенаправляет на нужный дашборд с `&kiosk=1`:

```text
/index.php?enter=guest&request=zabbix.php%3Faction%3Ddashboard.view%26dashboardid%3D419%26kiosk%3D1
```

Этот URL относительный (same-origin): Apache внутри контейнера проксирует запросы к Zabbix (`ZABBIX_UPSTREAM`, по умолчанию `http://192.168.218.72:8010`), поэтому cookie гостевой сессии Zabbix остаётся first-party и работает внутри `iframe`, а HTTPS-страница не блокирует HTTP-дашборд как mixed content. `docker/entrypoint.sh` генерирует `/etc/apache2/it-class-zabbix-proxy.conf`; все пути, кроме `/`, `/class/`, `/health`, `/api/` и `/static/`, проксируются в Zabbix и защищены той же HTTP Basic Auth. При проксировании в HTML Zabbix перед `</head>` внедряется стиль `.btn-kiosk, .header-kioskmode-controls { display: none !important; }` (через `mod_substitute`), скрывающий кнопку выхода из режима киоска. У пользователя `guest` в Zabbix должен быть доступ к дашборду `419`.

## Скрипты

Вертикальный список из 9 кнопок формируется из `SCRIPTS` в `app/script_catalog.py`. Кнопка отправляет `POST /api/run/<id>` с заголовком `X-Requested-With: XMLHttpRequest` (защита от межсайтовых POST-запросов), backend запускает соответствующий `.sh`-файл из `scripts/` через `bash` (таймаут 10 с, при превышении завершается всё дерево процессов) и возвращает JSON с полем `output`, который показывается в модальном окне вывода. Вывод ограничен `SCRIPT_MAX_OUTPUT_CHARS` (20 000 символов). Скрипты получают урезанное окружение без логина и пароля Basic Auth.

Чтобы изменить поведение кнопки, отредактируйте соответствующий файл в `scripts/` (или укажите другой файл и название в `app/script_catalog.py`). Скрипты должны быть в кодировке UTF-8 и с переводами строк LF. В Docker bash устанавливается в образ; при локальном запуске на Windows backend сам находит Git Bash, либо используйте переменную `BASH_BIN` с полным путём к `bash.exe`.

## Разработка, тесты и линтер

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest
```

Те же проверки запускаются в GitHub Actions (`.github/workflows/ci.yml`) при каждом push и pull request.

## Зависимости

Все Python-зависимости приложения, включая транзитивные пакеты Flask, зафиксированы в `requirements.txt`. После добавления или изменения пакетов обновляйте этот файл. `mod_wsgi` в `requirements.txt` не входит: он собирается и устанавливается в Docker-образе (см. `Dockerfile`).
