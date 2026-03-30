import time
from celery import shared_task

from app.telegram.publisher import post_to_channel
from app.redis_sync import get_sync_redis
from app.utils.logging import get_logger

logger = get_logger(__name__)


def _decode_hash(data: dict) -> dict:
    """Декодирует bytes-ключи и значения из redis hgetall"""
    if not data:
        return {}
    return {
        (k.decode("utf-8") if isinstance(k, bytes) else k):
        (v.decode("utf-8") if isinstance(v, bytes) else v)
        for k, v in data.items()
    }


@shared_task(bind=True, max_retries=3, name="publish_to_telegram")
def publish_to_telegram_task(self, generated_key: str):
    redis = get_sync_redis()

    try:
        raw_data = redis.hgetall(generated_key)
        if not raw_data:
            logger.error(f"Сгенерированный пост не найден: {generated_key}")
            return 0

        data = _decode_hash(raw_data)

        # Проверяем, не опубликован ли уже
        if data.get("is_published") in ("1", "true"):
            logger.info(f"Пост уже опубликован ранее, пропускаем: {generated_key}")
            return 0

        title = data.get("new_title") or data.get("original_title") or "Без заголовка"
        text = data.get("generated_post", "")

        if not text:
            logger.warning(f"Пустой текст поста для ключа {generated_key}")
            return 0

        logger.info(f"Публикация в Telegram: {title[:80]}...")

        post_to_channel(title=title, text=text)

        # Отмечаем как опубликованный
        redis.hset(generated_key, mapping={
            "is_published": "1",
            "published_at": time.strftime("%Y-%m-%d %H:%M:%S")
        })

        logger.info(f"Пост успешно опубликован → {generated_key}")
        return 1

    except Exception as e:
        logger.exception(f"Ошибка публикации поста {generated_key}")
        raise self.retry(exc=e, countdown=30)