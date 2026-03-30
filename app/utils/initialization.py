"""Инициализация дефолтных настроек в Redis.

Модуль содержит утилиту `initialize_default_settings`, которая проверяет
наличие базовых данных (набор ключевых слов, список исходных сайтов и
Telegram-каналов) и создаёт их при первом запуске приложения.

Функция безопасна для повторного вызова — если ключи уже существуют, то
ни одной записи не перезаписывается.
"""

import redis.asyncio as aioredis

from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def initialize_default_settings(redis: aioredis.Redis) -> None:
    """Инициализировать базовые ключи и источники в Redis, если их нет.

    Функция выполняет следующие шаги:
    1. Если множество `keywords` пустое — добавляет ключевые слова из настроек.
    2. Пробегает список `site_sources` и создаёт HASH-ключи `site_sources:{name}`
       с полями `name` и `url`, если таких ключей ещё нет.
    3. Аналогично создаёт ключи `tg_sources:{name}` для Telegram-источников.

    Args:
        redis (aioredis.Redis): Асинхронный клиент Redis, ожидается уже
            инициализированный (например, из `init_redis_pool`).

    Returns:
        None

    Примечание:
        Функция логирует свои действия и безопасна при повторном вызове
        (не перезаписывает существующие записи).
    """
    # --- Инициализация ключевых слов ---------------------------------------
    default_keywords = settings.words

    count_before = await redis.scard("keywords")
    if count_before == 0:
        logger.info("Redis пуст → добавляем дефолтные ключевые слова")
        for kw in default_keywords:
            await redis.sadd("keywords", kw)
        logger.info(f"Добавлено {len(default_keywords)} дефолтных ключевых слов")
    else:
        logger.debug(f"Ключевые слова уже существуют ({count_before} шт), пропускаем инициализацию")

    # --- Инициализация сайтов -----------------------------------------------
    default_sites = settings.site_sources

    for site in default_sites:
        key = f"site_sources:{site['name']}"
        exists = await redis.exists(key)
        if not exists:
            logger.info("Добавляем дефолтный источник: %s", site['name'])
            await redis.hset(key, mapping={
                "name": site["name"],
                "url": site["url"]
            })
        else:
            logger.debug(f"Источник site_sources: {site['name']} уже существует!")

    # --- Инициализация телеграм-каналов ----------------------------------------
    default_tg_channels = settings.tg_sources

    for tg_channel in default_tg_channels:
        key = f"tg_sources:{tg_channel['name']}"
        exists = await redis.exists(key)
        if not exists:
            logger.info("Добавляем дефолтный источник: %s", tg_channel['name'])
            await redis.hset(key, mapping={
                "name": tg_channel["name"],
            })
        else:
            logger.debug(f"Источник tg_sources: {tg_channel['name']} уже существует!")
