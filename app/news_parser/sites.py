"""Парсинг веб-сайтов и RSS-лент.

Модуль содержит утилиты для извлечения чистого текста из HTML и парсинга RSS
лент в единый формат постов: dict с ключами title, link, summary, published_at.
"""

from datetime import datetime

import feedparser
import httpx
from bs4 import BeautifulSoup


def html_to_text(html: str) -> str:
    """Извлечь текст из HTML, удаляя изображения и ссылки.

    Args:
        html (str): HTML-контент статьи/аннотации.

    Returns:
        str: Очищенный текст без тегов, ссылок и картинок.
    """
    soup = BeautifulSoup(html, "html.parser")
    # Удаляем все картинки
    for img in soup.find_all("img"):
        img.decompose()

    # Удаляем все ссылки целиком
    for a in soup.find_all("a"):
        a.decompose()
    return soup.get_text(strip=True)


def parse_rss(url: str):
    """Скачать и распарсить RSS-ленту, вернуть список постов.

    Args:
        url (str): URL RSS-ленты.

    Returns:
        list[dict]: Список постов, каждый пост содержит 'title', 'link', 'summary', 'published_at'.
    """
    with httpx.Client(timeout=10, follow_redirects=True) as client:
        r = client.get(url)
        r.raise_for_status()
        feed = feedparser.parse(r.text)

        posts = []
        for entry in feed.entries:
            published = None
            # преобразуем дату публикации в объект datetime
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published = datetime(*entry.published_parsed[:6])

            posts.append({
                "title": entry.title,
                "link": entry.link,
                "summary": html_to_text(entry.summary),
                "published_at": published
            })

        return posts


# выполняем smoke-тест для функции rss-парсинга
if __name__ == "__main__":
    url = "https://habr.com/ru/rss/"
    posts = parse_rss(url)

    for post in posts:
        print(f"{post['published_at']} | {post['title']}")
        print(post['link'])
        print(post['summary'])
        print("-" * 80)
