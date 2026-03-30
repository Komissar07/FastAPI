"""Сервис управления списком источников (сайты и Telegram).

Функции этого модуля читают ключи из Redis и возвращают списки объектов схем
`SiteSourceOut` и `TgSourceOut` для дальнейшего использования в приложении.
"""

from app.schemas.site_sources import SiteSourceOut
from app.schemas.tg_sources import TgSourceOut
from app.utils.logging import get_logger

logger = get_logger(__name__)


def get_all_site_sources(redis) -> list[SiteSourceOut]:
    """Считать все сайт-источники из Redis и вернуть их как список схем.

    Args:
        redis: Клиент Redis.

    Returns:
        list[SiteSourceOut]: Список источников сайтов с полями name, url и last_post_at.
    """
    sources: list[SiteSourceOut] = []

    keys = redis.keys("site_sources:*")
    if not keys:
        return []

    for key in sorted(keys):
        # Берем все поля HASH как словарь str → str
        data = redis.hgetall(key)
        if not data:
            logger.warning(f"HASH ключ пуст или неверный формат: {key}")
            continue

        name = data.get("name")
        url = data.get("url")
        last_post_at = data.get("last_post_at")
        if name and url:
            sources.append(SiteSourceOut(name=name, url=url, last_post_at=last_post_at))
        else:
            logger.warning(f"HASH ключ не содержит необходимых полей: {key}")

    return sources


def get_all_tg_sources(redis) -> list[TgSourceOut]:
    """Считать все Telegram-источники из Redis и вернуть их как список схем.

    Args:
        redis: Клиент Redis.

    Returns:
        list[TgSourceOut]: Список Telegram-источников с полями name и last_post_at.
    """
    sources: list[TgSourceOut] = []

    keys = redis.keys("tg_sources:*")
    if not keys:
        return []

    for key in sorted(keys):
        # Берем все поля HASH как словарь str → str
        data = redis.hgetall(key)
        if not data:
            logger.warning(f"HASH ключ пуст или неверный формат: {key}")
            continue

        name = data.get("name")
        last_post_at = data.get("last_post_at")
        if name:
            sources.append(TgSourceOut(name=name, last_post_at=last_post_at))
        else:
            logger.warning(f"HASH ключ не содержит необходимых полей: {key}")

    return sources


if __name__ == "__main__":
    from app.redis_sync import get_sync_redis

    for source in get_all_site_sources(get_sync_redis()):
        print(source)
