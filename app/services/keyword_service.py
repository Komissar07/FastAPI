"""Сервис для работы с ключевыми словами фильтрации.

Функции читают набор ключевых слов из Redis и предоставляют утилиты для
проверки, проходит ли новость по этим ключам.
"""


def get_all_keywords(redis) -> list[str]:
    """Вернуть отсортированный список ключевых слов из Redis.

    Args:
        redis: Клиент Redis.

    Returns:
        list[str]: Список ключевых слов (str).
    """
    keywords = redis.smembers("keywords")
    return sorted(
        k.decode() if isinstance(k, bytes) else k
        for k in keywords
    )


def matches_keywords(redis, news: dict) -> bool:
    """Проверить, содержит ли новость хотя бы одно ключевое слово.

    Ищем совпадения в title и summary. Если набор ключевых слов пуст,
    функция возвращает True (т.е. фильтр пропускает всё).

    Args:
        redis: Клиент Redis.
        news (dict): Словарь с полями 'title' и опционально 'summary'.

    Returns:
        bool: True если найдено хотя бы одно ключевое слово, иначе False.
    """
    keywords = get_all_keywords(redis)

    if not keywords:
        return True  # если фильтр пуст — пропускаем всё

    text = f"{news['title']} {news.get('summary', '')}".lower()

    return any(word.lower() in text for word in keywords)
