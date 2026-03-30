"""Публикация сообщений в Telegram-канал через Telethon."""

import asyncio
from datetime import datetime

from telethon import TelegramClient
from telethon.sessions import StringSession

from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


# --- Функция публикации поста ---
def post_to_channel(title: str, text: str):
    """Отправить пост в канал, указанный в настройках.

    Args:
        title (str): Заголовок поста.
        text (str): Основной текст поста.
    """
    async def _publish_post():
        async with TelegramClient(StringSession(settings.tg_session), settings.tg_api_id, settings.tg_api_hash) as client:
            # Получаем сущность канала
            entity = await client.get_entity(settings.tg_channel)

            # Формируем сообщение с текущим временем
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"{title}\n\n{text}\n\n🕒 {now}"

            # Отправляем сообщение в канал
            await client.send_message(entity, message)
            print(f"Пост отправлен в канал {settings.tg_channel}")

    return asyncio.run(_publish_post())


if __name__ == "__main__":
    title = "Тестовый заголовок"
    text = "Это текст поста."
    post_to_channel(title, text)
