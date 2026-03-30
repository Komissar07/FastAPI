"""Парсер сообщений из Telegram-каналов с помощью Telethon."""

import asyncio

from telethon import TelegramClient
from telethon.sessions import StringSession

from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


def pars_tg_channel(channel: str):
    """Получить последние сообщения из Telegram-канала.

    Args:
        channel (str): Название/идентификатор канала (например, '@somechannel').

    Returns:
        list[dict]: Список сообщений в формате, совместимом с парсингом сайтов:
            каждый элемент содержит 'title', 'link', 'summary', 'published_at'.
    """
    async def _parse():
        async with TelegramClient(StringSession(settings.tg_session), settings.tg_api_id, settings.tg_api_hash) as client:
            posts = []
            async for msg in client.iter_messages(channel, limit=settings.max_news_per_source_per_run):
                posts.append({
                    "title": '',
                    "link": f"https://t.me/{channel}/{msg.id}",
                    "summary": msg.text,
                    "published_at": msg.date
                })

        return posts

    return asyncio.run(_parse())


if __name__ == '__main__':
    CHANNEL = "@techmedia"

    posts = pars_tg_channel(CHANNEL)
    for post in posts:
        print("title:", post.get('title'))
        print("link:", post.get('link'))
        print("summary:", post.get('summary'))
        print("published_at:", post.get('published_at'))
        print("-" * 40)
