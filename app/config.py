"""Централизованные настройки приложения на базе Pydantic.

Значения берутся из `local_settings.py` — в нём должны быть определены
константы используемые проектом (ключи API, список источников и т.п.).
"""

from pydantic import BaseModel
from local_settings import *  # noqa

try:
    from local_settings import (
        API_ID, API_HASH, TG_SESSION, CHANNEL_USERNAME,
        AI_URL, AI_API_KEY, REDIS_URL,
        PARSING_INTERVAL_MINUTES, KEYWORDS,
        TG_SOURCES, SITE_SOURCES,
        MAX_NEWS_PER_SOURCE_PER_RUN,
    )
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
