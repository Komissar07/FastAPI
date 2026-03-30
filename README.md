# AI News Telegram Bot

> 🤖 Автоматический Telegram-канал с новостями, сгенерированными с помощью AI

Сервис автоматизации новостного Telegram-канала с использованием искусственного интеллекта для генерации постов на основе собранных новостей из различных источников.

## 📋 Описание

AI News Telegram Bot — это Python-проект с асинхронной архитектурой, который:

- **Собирает новости** из различных источников (новостные сайты и Telegram-каналы)
- **Фильтрует** их по ключевым словам и удаляет дубликаты
- **Генерирует** привлекательные посты с помощью AI
- **Публикует** готовый контент в ваш Telegram-канал

## 🛠 Технологии

| Технология | Назначение |
|------------|------------|
| **FastAPI** | REST API для управления источниками, ключевыми словами и мониторинга |
| **Celery** | Асинхронная очередь задач для парсинга, генерации и публикации |
| **Redis** | Брокер сообщений Celery и хранилище данных (ключи-значения) |
| **Telethon** | Telegram API для чтения каналов и публикации постов |
| **BeautifulSoup4** | Парсинг HTML-страниц новостных сайтов |
| **OpenAI** (или совместимый API) | Генерация постов с помощью AI |
| **Pydantic** | Валидация данных и схемы API |
| **Docker Compose** | Контейнеризация Redis |

## 📁 Структура проекта

```
ai-news-bot/
├── app/                          # Основной код приложения
│   ├── ai/                       # AI-генератор постов
│   │   └── generator.py
│   ├── api/v1/                   # REST API эндпоинты
│   │   ├── keywords.py           # Управление ключевыми словами
│   │   ├── site_sources.py       # Управление источниками-сайтами
│   │   ├── tg_sources.py         # Управление Telegram-источниками
│   │   ├── posts.py              # Посты
│   │   ├── filtered_posts.py     # Отфильтрованные посты
│   │   ├── history.py            # История публикаций
│   │   └── generate.py           # Ручная генерация постов
│   ├── news_parser/              # Парсеры новостей
│   │   ├── sites.py              # Парсинг сайтов (Habr, РБК, VC, Tproger)
│   │   └── telegram.py           # Парсинг Telegram-каналов через Telethon
│   ├── schemas/                  # Pydantic-схемы для API
│   ├── services/                 # Бизнес-логика
│   │   ├── dedup_service.py      # Удаление дубликатов
│   │   ├── filter_service.py     # Фильтрация постов
│   │   ├── keyword_service.py    # Работа с ключевыми словами
│   │   └── source_service.py     # Управление источниками
│   ├── tasks/                    # Celery-задачи
│   │   ├── parse_sites.py        # Парсинг сайтов
│   │   ├── parse_tg.py           # Парсинг Telegram-каналов
│   │   ├── filter.py             # Фильтрация новостей
│   │   ├── generate.py           # AI-генерация постов
│   │   ├── publish.py            # Публикация в Telegram
│   │   └── run_pipeline.py       # Запуск всего пайплайна
│   ├── telegram/                 # Telegram-интеграция
│   │   └── publisher.py          # Публикатор постов
│   ├── utils/                    # Утилиты
│   │   ├── initialization.py     # Инициализация настроек
│   │   └── logging.py            # Настройка логирования
│   ├── config.py                 # Конфигурация приложения
│   ├── dependencies.py           # Зависимости FastAPI
│   ├── main.py                   # Точка входа FastAPI
│   └── redis_sync.py             # Синхронный Redis-клиент
├── celery_app.py                 # Конфигурация Celery
├── celery_worker.py              # Запуск Celery-воркера
├── run_pipeline.py               # Ручной запуск пайплайна
├── tg_bot.py                     # Генерация сессии Telegram
├── docker-compose.yml            # Docker Compose (только Redis)
├── requirements.txt              # Python-зависимости
└── local_settings.py             # Файл настроек
```

## ⚡ Быстрый старт

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd ai-news-bot
```

### 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 3. Настройка конфигурации

Создайте файл `local_settings.py` в корне проекта:

```python
# Telegram API (получить на my.telegram.org)
API_ID = 12345678
API_HASH = "your_api_hash_here"
TG_SESSION = "your_session_string"  # Сгенерировать через tg_bot.py
CHANNEL_USERNAME = "@your_channel"

# AI-настройки (OpenAI или совместимый API)
AI_URL = "https://api.openai.com/v1/chat/completions"
AI_API_KEY = "your_openai_api_key"

# Redis
REDIS_URL = "redis://localhost:6379/0"

# Парсинг
PARSING_INTERVAL_MINUTES = 30
MAX_NEWS_PER_SOURCE_PER_RUN = 10

# Ключевые слова для фильтрации
KEYWORDS = ["AI", "технологии", "программирование", "новости"]

# Telegram-источники новостей
TG_SOURCES = ["@tproger", "@habr"]

# Сайты-источники новостей
SITE_SOURCES = [
    {"name": "habr", "url": "https://habr.com/ru/news/"},
    {"name": "rbk", "url": "https://www.rbc.ru/"},
    {"name": "vc", "url": "https://vc.ru/new"},
    {"name": "tproger", "url": "https://tproger.ru/news/"},
]
```

### 4. Запуск Redis

```bash
# Через Docker Compose
docker compose up --build

# Или напрямую (если Redis установлен)
redis-server
```

### 5. Генерация Telegram-сессии

```bash
python tg_bot.py
```

Следуйте инструкциям для входа в аккаунт. Скопируйте полученную строку сессии в `local_settings.py`.

### 6. Запуск приложения

#### FastAPI-сервер:

```bash
uvicorn app.main:app --reload
```

После запуска доступны:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health check**: http://localhost:8000/health

#### Celery-воркер:

```bash
celery -A celery_app worker --loglevel=info
```

#### Celery Beat (планировщик):

```bash
celery -A celery_app beat --loglevel=info
```

## 🔧 Настройка Telegram API

1. Перейдите на [my.telegram.org](https://my.telegram.org)
2. Войдите в свой аккаунт
3. Создайте новое приложение (API development tools)
4. Скопируйте `API_ID` и `API_HASH`
5. Используйте `tg_bot.py` для генерации сессии

## 📡 API Эндпоинты

### Управление источниками

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/v1/site_sources/` | Список сайтов-источников |
| POST | `/api/v1/site_sources/` | Добавить сайт-источник |
| GET | `/api/v1/tg_sources/` | Список Telegram-источников |
| POST | `/api/v1/tg_sources/` | Добавить Telegram-источник |

### Управление ключевыми словами

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/v1/keywords/` | Список ключевых слов |
| POST | `/api/v1/keywords/` | Добавить ключевое слово |
| DELETE | `/api/v1/keywords/{id}` | Удалить ключевое слово |

### Посты и история

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/v1/posts/` | Список всех постов |
| GET | `/api/v1/filtered_posts/` | Отфильтрованные посты |
| GET | `/api/v1/history/` | История публикаций |

### Генерация

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/v1/generate/` | Ручная генерация поста |

### Система

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/health` | Проверка состояния сервиса |

## ⚙️ Архитектура пайплайна

### Этап 1: Парсинг сайтов (`parse_site_task`)

- Загружает HTML с новостных страниц
- Извлекает title, url, summary, published_at
- Сохраняет в Redis с ключом `news:raw:site:{source_name}:{id}`

### Этап 2: Парсинг Telegram (`parse_tg_task`)

- Читает последние сообщения из указанных каналов через Telethon
- Сохраняет в Redis с ключом `news:raw:tg:{source_name}:{id}`

### Этап 3: Фильтрация (`filter_posts_task`)

- Проверяет посты по ключевым словам
- Удаляет дубликаты
- Перемещает отфильтрованные в `news:filtered:*`

### Этап 4: AI-генерация (`generate_post_task`)

- Отправляет текст новости в AI API
- Генерирует пост по настроенному промпту
- Сохраняет в `news:generated:*`

### Этап 5: Публикация (`post_to_channel_task`)

- Публикует сгенерированный пост в Telegram-канал
- Логирует результат

## 💾 Структура данных в Redis

| Ключ | Описание |
|------|----------|
| `site_sources:{name}` | Источники-сайты (hash) |
| `tg_sources:{name}` | Telegram-источники (hash) |
| `keywords` | Список ключевых слов (set) |
| `news:raw:*` | Сырые посты после парсинга |
| `news:filtered:*` | Отфильтрованные посты |
| `news:generated:*` | Сгенерированные AI-посты |
| `news:published:*` | Опубликованные посты |

## 🔨 Утилиты

### Генерация Telegram-сессии

```bash
python tg_bot.py
```

### Ручной запуск пайплайна

```bash
python run_pipeline.py
```

## 📝 Конфигурация

### Переменные окружения и настройки

| Параметр | Описание | Пример |
|----------|----------|--------|
| `API_ID` | Telegram API ID | `12345678` |
| `API_HASH` | Telegram API Hash | `your_api_hash` |
| `TG_SESSION` | Сессия Telegram | `session_string` |
| `CHANNEL_USERNAME` | Канал для публикации | `@your_channel` |
| `AI_URL` | URL AI API | `https://api.openai.com/v1/chat/completions` |
| `AI_API_KEY` | API ключ AI | `sk-...` |
| `REDIS_URL` | URL Redis | `redis://localhost:6379/0` |
| `PARSING_INTERVAL_MINUTES` | Интервал парсинга (минуты) | `30` |
| `MAX_NEWS_PER_SOURCE_PER_RUN` | Макс. новостей за раз | `10` |


## 🧩 Расширение функциональности

### Добавление нового сайта-источника

1. Добавьте URL в `SITE_SOURCES` в `local_settings.py`
2. При необходимости настройте парсинг в `app/news_parser/sites.py`

### Добавление нового Telegram-источника

1. Добавьте канал в `TG_SOURCES` в `local_settings.py`
2. Убедитесь, что бот имеет доступ к каналу

### Настройка AI-промпта

Измените промпт в файле `app/ai/generator.py` для настройки стиля генерации постов.

## 🐛 Устранение неполадок

### Ошибка подключения к Redis

```bash
# Проверьте, что Redis запущен
docker-compose ps

# Перезапустите Redis
docker-compose restart redis
```

### Ошибка Telegram API

- Проверьте `API_ID` и `API_HASH` в `local_settings.py`
- Убедитесь, что сессия не истекла, перегенерируйте через `tg_bot.py`

### Ошибки AI API

- Проверьте `AI_API_KEY` в настройках
- Проверьте доступность `AI_URL`

***
## Проект создан в рамках учебного задания по FastAPI/Celery/Redis.

### Чек-лист

- [x] Сбор новостей (сайты)
- [x] Сбор новостей (Telegram)
- [x] Фильтрация новостей
- [x] AI-генерация постов
- [x] Публикация в Telegram
- [x] API-управление
- [x] API-фильтры
- [x] История постов
- [x] Генерация вручную
- [x] Документация API
- [x] Логирование