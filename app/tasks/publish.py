from celery import shared_task
from app.redis_sync import get_sync_redis
from app.utils.logging import get_logger
from app.telegram.publisher import post_to_channel

logger = get_logger(__name__)


@shared_task(bind=True, name='post_to_channel', max_retries=3)
def post_to_channel_task(self, generated_key: str):
    redis = get_sync_redis()

    try:
        data = redis.hgetall(generated_key)
        if not data:
            logger.warning(f"Сгенерированная новость не найдена: {generated_key}")
            return 0

        title = data.get('new_title', '')
        summary = data.get('generated_post', '')

        post_to_channel(title, summary)
        redis.delete(generated_key)

        logger.info(f"Новость успешно опубликована: {title}")
        return 1

    except Exception as e:
        logger.error(f"Ошибка при публикации новости: {e}")
        raise self.retry(exc=e, countdown=60)
