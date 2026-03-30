"""Утилита для генерации строки сессии Telethon для Telegram API.

Запуск скрипта создаст временный клиент и выведет в консоль сохранённую
строку сессии, которую можно использовать в `local_settings.py`.
"""

import asyncio

from telethon import TelegramClient
from telethon.sessions import StringSession

from app.config import settings


async def main():
    """Создать и вывести строку сессии Telethon.

    Используйте полученную строку для настройки `TG_SESSION` в `local_settings.py`.
    """
    async with TelegramClient(StringSession(), settings.tg_api_id, settings.tg_api_hash) as client:
        print(client.session.save())


asyncio.run(main())