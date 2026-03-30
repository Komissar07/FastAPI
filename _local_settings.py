# Telegram API (получить на my.telegram.org)
API_ID = 12345678
API_HASH = "your_api_hash_here"
TG_SESSION = "your_session_string"  # Сгенерировать через tg_bot.py
CHANNEL_USERNAME = "@your_channel"

# AI-настройки (OpenAI или совместимый API)
AI_URL = "https://api.openai.com/v1/chat/completions"
AI_API_KEY = "your_openai_api_key"

# --- Redis -------------------------------------------------------------------
REDIS_URL = "redis://127.0.0.1:6379/0"

# --- Периодичность парсинга (Celery Beat) ------------------------------------
PARSING_INTERVAL_MINUTES = 30

# --- Максимальное число новостей на источник ---------------------------------
MAX_NEWS_PER_SOURCE_PER_RUN = 10

# --- Дефолтные ключевые слова ------------------------------------------------
KEYWORDS = ["python", "ai", "startup", "telegram", "fastapi", "gpt", "программирование", "нейросеть"]

# --- Telegram-каналы и сайты -------------------------------------------------
TG_SOURCES = [
    {"name": "@techmedia"},
    {"name": "@IT_today_ru"},
]

SITE_SOURCES = [
    {"name": "habr", "url": "https://habr.com/ru/rss/"},
    {"name": "rbc", "url": "https://rssexport.rbc.ru/rbcnews/news/30/full.rss"},
    {"name": "vc", "url": "https://vc.ru/rss"},
    {"name": "tproger", "url": "https://tproger.ru/feed/"},
]
