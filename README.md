# API для лендинга разработчика

Backend-сервис на FastAPI принимает обращения с формы обратной связи, валидирует их, ограничивает частоту запросов, анализирует текст с помощью AI, отправляет уведомления по email и ведёт файловую статистику.

## 1. Как запустить проект

### Инструкция по установке и запуску

Требования: Python 3.10 или новее и [uv](https://docs.astral.sh/uv/). Из корня проекта выполните:

```bash
cp .env.example .env
uv sync --group dev
uv run fastapi dev
```

API будет доступен по адресу `http://localhost:8000`, Swagger UI — `http://localhost:8000/docs`, ReDoc -- `http://localhost:8000/redoc`. Проверить запуск можно запросом:

```bash
curl http://localhost:8000/api/health
```

Для production-режима используйте `uv run fastapi run`. Точка входа `app.main:app` уже задана в `pyproject.toml`.

#### Подготовка Mailtrap и Postman для интеграционного запуска

Отправка писем во время разработки и интеграционного тестирования проверялась с помощью сервиса **Mailtrap**. Для повторения полного сценария создайте Mailtrap SMTP integration и перенесите выданные параметры в `.env`: `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_FROM`; затем установите `SMTP_USE_TLS=true` и `EMAIL_ENABLED=true`.

Если используется Mailtrap Demo Domain, письма разрешено отправлять только на email владельца Mailtrap-аккаунта. Поэтому после импорта `postman/developer-portfolio-api.postman_collection.json` откройте Variables коллекции и проверьте:

- `baseUrl` — адрес запущенного API, по умолчанию `http://localhost:8000`;
- `contactEmail` — замените `replace-me@example.com` на email владельца Mailtrap-аккаунта;
- `expectedAiProviderStatus` — `fallback`, если AI отключён или API-квота недоступна; `success`, если настроенный AI API работает;
- `runRateLimitTest` и `runSmtpFailureTest` — оставьте `false` для основного прогона и включайте только при отдельном запуске соответствующих сценариев.

У уже импортированной коллекции значения не обновляются автоматически после изменения JSON-файла в репозитории. При обновлении коллекции импортируйте её повторно либо вручную измените Current/Session Value в Postman. Переменные `metricsBefore_*` и `lastAiProviderStatus` являются служебными и заполняются тестами автоматически.

Папки `Rate limit — запускать отдельно` и `SMTP failure — запускать отдельно` по умолчанию отключены. Их pre-request scripts вызывают `pm.execution.skipRequest()`, пока соответствующий флаг не установлен в строку `true`. В этом случае HTTP-запрос вообще не отправляется, поэтому `/api/contact` не появляется в логах backend.

Для проверки rate limit:

1. Установите Current/Session Value `runRateLimitTest=true` и `rateLimitAttempt=1`.
2. Очистите `storage/data/rate_limits.json` либо дождитесь завершения окна ограничения.
3. Запустите всю папку через **Run folder / Collection Runner**. Обычная кнопка **Send** выполнит только одну попытку, тогда как Runner последовательно выполнит шесть попыток: пять ответов `202` и один `429`.

Для проверки SMTP failure:

1. Установите Current/Session Value `runSmtpFailureTest=true`.
2. Запустите backend с `EMAIL_ENABLED=true` и заведомо недоступным SMTP, например `SMTP_HOST=127.0.0.1` и `SMTP_PORT=1`.
3. Полностью перезапустите backend после изменения `.env`, затем запустите папку SMTP failure. Ожидаемый результат — `502 email_delivery_failed`.

После отдельных сценариев верните оба флага в `false` и восстановите рабочие SMTP-настройки.

### Настройка переменных окружения

Приложение читает переменные процесса и локальный файл `.env`. Скопируйте `.env.example` в `.env`; сам `.env` исключён из Git.

| Группа | Переменные | Назначение |
| --- | --- | --- |
| Приложение | `APP_NAME`, `APP_VERSION`, `APP_ENV`, `APP_DEBUG`, `APP_HOST`, `APP_PORT` | Имя, версия, окружение и сетевые настройки |
| Логи и данные | `LOG_LEVEL`, `LOG_DIR`, `LOG_FILE`, `DATA_DIR` | Пути файлового хранения и уровень логирования |
| CORS | `CORS_ALLOW_ORIGINS`, `CORS_ALLOW_METHODS`, `CORS_ALLOW_HEADERS`, `CORS_ALLOW_CREDENTIALS` | Разрешённые источники, методы и заголовки |
| Rate limit | `RATE_LIMIT_MAX_REQUESTS`, `RATE_LIMIT_WINDOW_SECONDS`, `RATE_LIMIT_FILE` | Максимум запросов и окно ограничения |
| Email | `EMAIL_ENABLED`, `SITE_OWNER_EMAIL`, `EMAIL_FROM`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_USE_TLS` | Отправка уведомления владельцу и автоответа пользователю |
| AI | `AI_ENABLED`, `AI_API_KEY`, `AI_BASE_URL`, `AI_MODEL`, `AI_TIMEOUT_SECONDS` | OpenAI-совместимый провайдер и таймаут |

Без дополнительной настройки `AI_ENABLED=false` и `EMAIL_ENABLED=false`: AI использует fallback, а отправка email считается успешно пропущенной. Для полного интеграционного запуска включите обе опции и укажите действительные API- и SMTP-реквизиты.

### Команды для установки зависимостей

```bash
# runtime- и dev-зависимости из pyproject.toml/uv.lock
uv sync --group dev

# только runtime-зависимости
uv sync --no-dev

# форматирование и статическая проверка
uv run ruff format .
uv run ruff check .
```

## 2. Стек технологий

### Backend: язык, фреймворк, библиотеки

- Python `>=3.10` — язык приложения.
- FastAPI и Starlette — HTTP API, OpenAPI, middleware, CORS и обработчики исключений.
- Pydantic — схемы запросов/ответов и валидация формы.
- `filelock` — межпроцессная блокировка JSON-файлов.
- стандартная библиотека — `urllib` для AI HTTP-запроса, `smtplib` для SMTP, `logging` с `RotatingFileHandler`, атомарная запись файлов через `os.replace`.
- uv — установка и блокировка зависимостей; Ruff — форматирование и lint.

### AI: какие инструменты использованы

`AIService` обращается к OpenAI-совместимому Chat Completions endpoint. Модель задаётся через `AI_MODEL` (`gpt-4o-mini` по умолчанию), URL — через `AI_BASE_URL`. Ответ запрашивается в строгом JSON Schema и повторно проверяется Pydantic-моделью `ContactAIResult`.

## 3. Архитектура

### Структура проекта

```text
app/
├── api/routes/       # HTTP-эндпоинты contact, health, metrics
├── core/             # конфигурация, .env, logging, exception handlers
├── middleware/       # журналирование HTTP-запросов
├── repositories/     # атомарное JSON-хранилище, метрики, rate limit
├── schemas/          # Pydantic-схемы API и внутренних результатов
├── services/         # contact orchestration, AI, email, rate limit
└── main.py           # создание и настройка FastAPI-приложения
postman/              # Postman-коллекция интеграционных проверок
storage/              # runtime-логи и данные; создаётся автоматически
```

Поток `POST /api/contact`:

```text
HTTP request → Pydantic validation → ContactService
             → metrics/rate limit → AI or fallback
             → SMTP notifications → ContactResponse
```

### Паттерны проектирования

- Layered Architecture разделяет transport (`api`), DTO (`schemas`), бизнес-логику (`services`) и хранение (`repositories`).
- Service Layer: `ContactService` оркестрирует полный сценарий, не зависит от деталей HTTP-ответа.
- Repository: операции с метриками и лимитами скрывают формат JSON-хранилища.
- Dependency Injection через конструкторы сервисов позволяет заменять AI, email и repositories при тестировании.
- Application Factory: `create_application()` собирает FastAPI, middleware, handlers и роуты.
- Fallback: сбой или отключение AI не блокирует обращение.

### Объяснение выбора технологий

FastAPI даёт типизированный API и OpenAPI без отдельного слоя описания, Pydantic помещает проверку входа на границу системы, а синхронные endpoint-функции безопасно выполняют блокирующие `urllib`/SMTP-вызовы в thread pool FastAPI. JSON-файлы выбраны как простое хранилище для небольшого односерверного проекта; `filelock`, thread lock и атомарный `os.replace` защищают конкурентное обновление. Для нескольких инстансов или большого трафика эти repositories следует заменить на Redis/SQL без изменения service layer.

## 4. Реализация API

### Описание эндпоинтов

| Метод | Путь | Успех | Назначение |
| --- | --- | --- | --- |
| `GET` | `/api/health` | `200` | Состояние, имя, версия и окружение сервиса |
| `POST` | `/api/contact` | `202` | Полный цикл обработки обращения |
| `GET` | `/api/metrics` | `200` | Агрегированные счётчики обработки |

Интерактивная документация доступна в `/docs`, схема — в `/openapi.json`.

### Примеры запросов/ответов

Запрос:

```http
POST /api/contact HTTP/1.1
Content-Type: application/json

{
  "name": "Иван Петров",
  "phone": "+7 999 123-45-67",
  "email": "ivan@example.com",
  "comment": "Хочу обсудить разработку backend API для проекта."
}
```

Ответ с fallback при отключённом AI:

```json
{
  "status": "accepted",
  "message": "Обращение принято в обработку.",
  "request_id": "a6fa28a5-d0d1-48a1-b04e-7a184ca4d6c8",
  "ai": {
    "sentiment": "neutral",
    "inquiry_type": "other",
    "auto_reply": "Иван Петров, спасибо за обращение. Я получил ваше сообщение и вернусь с ответом после просмотра деталей.",
    "provider_status": "fallback"
  }
}
```

Метрики:

```json
{
  "total_requests": 1,
  "successful_requests": 1,
  "rate_limited_requests": 0,
  "ai_fallbacks": 1,
  "email_failures": 0
}
```

### Валидация и обработка ошибок

`ContactRequest` проверяет: имя 2-100 символов, телефон 7-30 символов и минимум 7 цифр, email простым regex, комментарий 10-÷2000 символов. Пробелы нормализуются, email приводится к нижнему регистру. Глобальный обработчик переводит стандартные сообщения Pydantic на русский, поэтому в публичном ответе нет фраз вроде `String should have at least 10 characters` или `Value error`.

- `422 validation_error` — вход не соответствует схеме; `details` содержит ошибки полей.
- `429 http_error` — превышен rate limit по IP или email.
- `502 email_delivery_failed` — SMTP не доставил уведомления.
- `500 internal_server_error` — непредвиденная ошибка; внутренние детали не раскрываются клиенту.

### Postman-тесты полного цикла

Импортируйте `postman/developer-portfolio-api.postman_collection.json`, задайте `baseUrl` и **обязательно замените `contactEmail=replace-me@example.com` на свой действующий email**. Если используется Mailtrap Demo Domain, `contactEmail` должен совпадать с email владельца Mailtrap-аккаунта: demo-домен не отправляет письма на произвольные адреса. Затем запустите папку `Основные проверки` через Collection Runner.

Коллекция содержит отдельные тесты с названиями `Запрос`, `Валидация`, `Бизнес-логика`, `AI`, `Отправка` и `Ответ`, а также сравнивает метрики до и после contact-запроса. При стандартном `.env` переменная коллекции `expectedAiProviderStatus=fallback` обеспечивает детерминированную проверку.

Переменные `metricsBefore_total_requests`, `metricsBefore_successful_requests`, `metricsBefore_rate_limited_requests`, `metricsBefore_ai_fallbacks`, `metricsBefore_email_failures` и `lastAiProviderStatus` являются служебными. Запрос «Метрики до полного цикла» заполняет их автоматически, а запрос «Метрики после полного цикла» использует сохранённые значения для проверки изменений бизнес-метрик. Редактировать или очищать их перед запуском не требуется; `sessionValue` в интерфейсе Postman — последнее автоматически сохранённое значение текущей сессии.

Чтобы проверить реальную AI-интеграцию, запустите приложение с `AI_ENABLED=true` и действительным ключом, затем установите `expectedAiProviderStatus=success`. Чтобы проверить реальную успешную SMTP-отправку, запустите основной сценарий с `EMAIL_ENABLED=true` и рабочими SMTP-настройками: `202` означает, что обе операции `send_message` завершились без SMTP-ошибки. Папки rate limit и SMTP failure по умолчанию пропускаются и запускаются отдельно по их описаниям; это не загрязняет основной детерминированный прогон.

## 5. AI-интеграция

### Какие AI-инструменты и для чего

AI интегрирован в обработку `POST /api/contact`. После валидации формы `AIService` передаёт имя и комментарий пользователя в OpenAI-совместимую модель. Интеграция нужна для трёх задач:

- определить тональность обращения: положительная, нейтральная или отрицательная;
- определить тип обращения: предложение работы, проект, консультация или другое;
- подготовить краткий персонализированный автоответ пользователю на русском языке.

Результат возвращается в поле `ai` ответа API и используется при формировании email-уведомлений. Строгая JSON-схема и Pydantic-модель ограничивают набор допустимых значений и не позволяют некорректному ответу AI попасть в дальнейшую обработку.

### Как реализован fallback

Fallback включается, если AI отключён, отсутствует API-ключ, истёк таймаут, произошла сетевая ошибка, провайдер вернул неожиданный JSON или результат не прошёл Pydantic-валидацию. Он возвращает `sentiment=neutral`, `inquiry_type=other`, стандартный персонализированный ответ и `provider_status=fallback`. Обращение продолжает обрабатываться, а `ai_fallbacks` увеличивается.

### Промпты, которые использовали

System prompt, отправляемый провайдеру:

```text
Ты анализируешь обращения с сайта разработчика. Определи тональность обращения, тип запроса и подготовь краткий вежливый ответ пользователю на русском языке.
```

User prompt формируется только из уже провалидированных данных:

```text
Имя: {name}
Сообщение: {comment}
```

Кроме промпта, запрос задаёт строгую JSON Schema с тремя обязательными полями и запрещает дополнительные поля.

## 6. Что сделано с помощью AI

### Какие части кода генерировались

С помощью AI были подготовлены базовый каркас FastAPI-приложения, первичная реализация `POST /api/contact`, структура сервисов и Pydantic-схем, тестовые сценарии, черновики README и Postman-проверок. После генерации решения проверялись и дорабатывались вручную.

### Какие промпты использовали

Промпты для разработки ставили следующие задачи:

- создать базовую структуру FastAPI-приложения на основе многослойной архитектуры;
- реализовать первичную версию `POST /api/contact` без внешних интеграций;
- подготовить структуру сервисов и Pydantic-схем для contact;
- создать черновики README и Postman-проверок;
- создать postman-сценарий для проверки полного цикла работы «запрос → валидация → бизнес-логика → AI → отправка → ответ»;
- оформить каждый обязательный раздел документации отдельным заголовком с конкретным описанием.

Промпты, которые приложение отправляет AI во время обработки обращения, приведены в разделе «Промпты, которые использовали» выше.

### Что пришлось исправлять вручную

После генерации вручную выполнялись:

- проведение тестирования и проверка полного цикла обработки обращения;
- разделение моделей, сервисов и прикладной логики по отдельным модулям;
- исправление ошибок в структуре проекта;
- упрощение перегруженных модулей и методов с чрезмерным количеством логики;
- сверка документации с фактическими настройками, статус-кодами и путями хранения;
- доработка Postman-сценариев: сравнение метрик, настройка AI-режима и изоляция проверок rate limit и SMTP failure.

## 7. Хранение данных

### Как реализовано хранение логов

HTTP middleware пишет метод, путь, статус, длительность и IP в `storage/logs/app.log` и stdout. `RotatingFileHandler` ограничивает файл 1 MiB и хранит пять резервных копий. Тела запросов и секреты не логируются.

### Как реализован rate limiting

Для каждой попытки сохраняются Unix timestamps по двум ключам: `ip:<client_ip>` и `email:<normalized_email>`. Просроченные записи удаляются скользящим окном; если любой ключ превышает `RATE_LIMIT_MAX_REQUESTS` за `RATE_LIMIT_WINDOW_SECONDS`, API отвечает `429`. Данные находятся в `storage/data/rate_limits.json`, обновляются под thread/file lock и заменяются атомарно.

### Где хранится статистика

Счётчики `total_requests`, `successful_requests`, `rate_limited_requests`, `ai_fallbacks`, `email_failures` хранятся в `storage/data/metrics.json` и доступны через `GET /api/metrics`. Путь можно изменить через `DATA_DIR` и `METRICS_FILE`; операции обновления используют ту же блокировку и атомарную запись.
