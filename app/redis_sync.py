"""Утилиты для работы с синхронным клиентом Redis.

Этот модуль предоставляет ленивую инициализацию глобального синхронного
Redis-клиента (`redis.Redis`) — удобна для использования в синхронных
контекстах, например внутри Celery-задач. Клиент создаётся один раз и
повторно возвращается при следующих вызовах.
"""

import redis

from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

_sync_redis: redis.Redis | None = None


def get_sync_redis() -> redis.Redis:
    """Вернуть глобальный синхронный Redis-клиент, инициализируя при необходимости.

    Клиент создаётся лениво при первом вызове с настройками из `app.config.settings`.
    При неудачном подключении функция логирует ошибку и выбрасывает `RuntimeError`.

    Returns:
        redis.Redis: Инициализированный клиент redis.

    Raises:
        RuntimeError: Если не удалось установить соединение с Redis.

    Пример:
        >>> r = get_sync_redis()
        >>> r.ping()
    """
    global _sync_redis

    if _sync_redis is None:
        logger.info("Инициализация sync Redis пула для Celery...")

        _sync_redis = redis.Redis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_keepalive=True,
            socket_timeout=10,
            socket_connect_timeout=10,
            retry_on_timeout=True,
            max_connections=20,
        )

        # Проверка подключения сразу при создании
        try:
            _sync_redis.ping()
            logger.info("sync Redis пул успешно инициализирован и проверен")
        except Exception as e:
            logger.error(f"Не удалось подключиться к sync Redis: {e}")
            _sync_redis = None
            raise RuntimeError(f"Redis connection failed: {e}") from e

    return _sync_redis
