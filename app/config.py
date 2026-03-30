"""Централизованные настройки приложения на базе Pydantic.

Значения берутся из `local_settings.py` — в нём должны быть определены
константы используемые проектом (ключи API, список источников и т.п.).
"""

from local_settings import *  # noqa
from pydantic import BaseModel

try:
    from local_settings import (AI_API_KEY, AI_URL, API_HASH, API_ID,
                                CHANNEL_USERNAME, KEYWORDS,
                                MAX_NEWS_PER_SOURCE_PER_RUN,
                                PARSING_INTERVAL_MINUTES, REDIS_URL,
                                SITE_SOURCES, TG_SESSION, TG_SOURCES)
except ImportError:
    raise ImportError("local_settings.py не найден в корне проекта")


class Settings(BaseModel):
    """Pydantic-модель конфигурации приложения.

    Атрибуты соответствуют значениям из local_settings.py и используются
    по всему проекту через объект `settings`.
    """
    tg_api_id: int = API_ID
    tg_api_hash: str = API_HASH
    tg_session: str = TG_SESSION
    tg_channel: str = CHANNEL_USERNAME
    ai_url: str = AI_URL
    ai_api_key: str = AI_API_KEY
    redis_url: str = REDIS_URL
    parsing_interval_minutes: int = PARSING_INTERVAL_MINUTES
    words: list[str] = KEYWORDS
    tg_sources: list[str] = TG_SOURCES
    site_sources: list[dict] = SITE_SOURCES
    log_level: str = "INFO"
    max_news_per_source_per_run: int = MAX_NEWS_PER_SOURCE_PER_RUN


settings = Settings.model_validate({})  # просто для валидации типов
