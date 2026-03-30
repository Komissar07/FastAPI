import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession
from app.config import settings


async def main():
    async with TelegramClient(StringSession(), settings.tg_api_id, settings.tg_api_hash) as client:
        print(client.session.save())


asyncio.run(main())