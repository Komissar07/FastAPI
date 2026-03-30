"""Сервис дедупликации и вспомогательные функции для работы с хешами контента.

Функции помогают нормализовать текст, генерировать хеши содержимого и
помечать посты как опубликованные/сохранённые для предотвращения дублей.
"""

import hashlib
import re

PUBLISHED_TTL = 7 * 24 * 60 * 60  # 1 неделя
FILTERED_TTL = 60 * 60  # 1 час


def normalize_text(text: str) -> str:
    """Нормализовать текст для хеширования.

    Убирает лишние пробелы, приводит к нижнему регистру и удаляет
    небуквенно-цифровые символы.
    """
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", "", text)
    return text.strip()


def generate_content_hash(title: str, summary: str | None = None) -> str:
    """Сгенерировать MD5-хеш контента на основе заголовка и краткого описания.

    Args:
        title (str): Заголовок новости.
        summary (str | None): Краткое содержание/резюме.

    Returns:
        str: MD5-хеш в шестнадцатеричном виде.
    """
    base = f"{title} {summary or ''}"
    normalized = normalize_text(base)
    return hashlib.md5(normalized.encode("utf-8")).hexdigest()


def is_duplicate(redis, content_hash: str) -> bool:
    """Проверить, существует ли хеш в наборе опубликованных.

    Возвращает True если запись с таким хешем уже помечена как опубликованная.
    """
    return redis.exists(f"published_hash:{content_hash}") == 1


def mark_as_published(redis, content_hash: str):
    """Пометить хеш как опубликованный (установить TTL).

    Args:
        redis: Клиент Redis.
        content_hash (str): Хеш контента.
    """
    redis.set(
        f"published_hash:{content_hash}",
        1,
        ex=PUBLISHED_TTL,
    )


def save_filtered(redis, news: dict, content_hash: str):
    """Сохранить отфильтрованную новость под ключом, включающим хеш.

    Args:
        redis: Клиент Redis.
        news (dict): Словарь с полями новости (title, url, summary, source, published_at).
        content_hash (str): Хеш содержимого.
    """
    redis.hset(
        f"filtered_news:{content_hash}",
        mapping={
            "title": news["title"],
            "url": news.get("url", ""),
            "summary": news.get("summary", ""),
            "source": news["source"],
            "published_at": news["published_at"],
        },
    )
    # --- Добавляем TTL ключ сроком на 1 час: 60 * 60 -----------------
    redis.expire(f"filtered_news:{content_hash}", FILTERED_TTL)
