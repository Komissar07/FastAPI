from telethon import TelegramClient
from telethon.sessions import StringSession
from app.config import settings
from app.utils.logging import get_logger
from pathlib import Path

logger = get_logger(__name__)


# BASE_DIR = Path(__file__).resolve().parent.parent  # подстрой под структуру
# SESSION_PATH = BASE_DIR / "tg_session"
# SESSION_FILE = SESSION_PATH.with_suffix(".session")
#
# print("SESSION FILE:", SESSION_FILE)
# print("EXISTS:", SESSION_FILE.exists())


def pars_tg_channel(channel: str):
    with TelegramClient(StringSession(settings.tg_session), settings.tg_api_id, settings.tg_api_hash) as client:
        posts = []
        for msg in client.iter_messages(channel, limit=settings.max_news_per_source_per_run):
            posts.append({
                "title": '',
                "link": f"https://t.me/{channel}/{msg.id}",
                "summary": msg.text,
                "published_at": msg.date
            })

    return posts


if __name__ == '__main__':
    CHANNEL = "@techmedia"

    posts = pars_tg_channel(CHANNEL)
    for post in posts:
        print("title:", post.get('title'))
        print("link:", post.get('link'))
        print("summary:", post.get('summary'))
        print("published_at:", post.get('published_at'))
        print("-" * 40)
