"""Пайплайн задач Celery для парсинга, фильтрации, генерации и публикации.

Этот модуль собирает отдельные Celery-задачи в единый workflow:
- парсинг сайтов и Telegram-источников,
- фильтрация собранных новостей,
- генерация постов с помощью AI,
- публикация в Telegram.

Функции в модуле используются как callbacks для chord/group/chain и
как вспомогательные утилиты для получения списка источников из Redis.
"""

from celery import chain, chord, group, shared_task

from app.redis_sync import get_sync_redis
from app.tasks.filter import filter_posts_task
from app.tasks.generate import generate_post_task
from app.tasks.parse_sites import parse_site_task
from app.tasks.parse_tg import parse_tg_task
from app.tasks.publish import publish_to_telegram_task


def get_all_sites_names():
    """Вернуть список имён всех сайтов-источников, зарегистрированных в Redis.

    Возвращает список строк — имён источников, которые хранятся в ключах
    с префиксом "site_sources:". Если ключи представлены в виде bytes,
    имя корректно декодируется при дальнейшей обработке.

    Returns:
        list[str]: Список имён сайтов-источников.
    """
    redis = get_sync_redis()
    keys = redis.keys("site_sources:*")
    return [key.split(":")[1] for key in keys]


def get_all_tg_names():
    """Вернуть список имён всех Telegram-источников, зарегистрированных в Redis.

    Returns:
        list[str]: Список имён Telegram-источников.
    """
    redis = get_sync_redis()
    keys = redis.keys("tg_sources:*")
    return [key.split(":")[1] for key in keys]


# --- Основная функция pipeline, теперь без .get() ---
def start_pipeline():
    """Запустить пайплайн парсинга и обработки новостей.

    Функция собирает задачи парсинга для всех доступных источников и
    запускает их внутри Celery chord, чтобы по завершении всех задач
    последовательно выполнить фильтрацию, генерацию и публикацию.

    Returns:
        celery.result.AsyncResult | None: Объект workflow или None при
        отсутствии источников или задач для запуска.
    """
    source_site_names = get_all_sites_names()
    source_tg_names = get_all_tg_names()

    if not (source_site_names or source_tg_names):
        print("Нет источников")
        return

    # --- 1. Парсинг ---
    parse_tasks = (
            [parse_site_task.s(source_name=name) for name in source_site_names] +
            [parse_tg_task.s(source_name=name) for name in source_tg_names]
    )

    if not parse_tasks:
        print("Нет задач для парсинга")
        return

    # --- 2. После парсинга → фильтрация → генерация → публикация ---
    workflow = chord(parse_tasks)(
        chain(
            filter_posts_task.s(),
            generate_all_posts.s(),
            publish_all_posts.s()
        )
    )

    print("Pipeline запущен через Celery. Задачи идут асинхронно.")
    return workflow


# --- Callback для генерации постов ---
@shared_task
def generate_all_posts(_):
    """Celery-callback: запустить генерацию постов для всех отфильтрованных новостей.

    Аргумент '_' присутствует потому, что функция используется как callback
    в chord и получает результирующее значение от предыдущих задач, которое
    здесь не требуется.

    Returns:
        int: Количество запущенных задач генерации.
    """
    redis = get_sync_redis()
    filtered_keys = redis.keys("news:filtered:*")

    if not filtered_keys:
        print("Нет отфильтрованных новостей для генерации")
        return 0

    print(f"Генерация запущена для {len(filtered_keys)} новостей")

    tasks = [
        generate_post_task.s(
            key.decode("utf-8") if isinstance(key, bytes) else key
        )
        for key in filtered_keys
    ]

    group(tasks).apply_async()
    return len(filtered_keys)


# --- Callback для публикации постов ---
@shared_task
def publish_all_posts(_):
    """Celery-callback: опубликовать все сгенерированные посты в Telegram.

    Аргумент '_' присутствует потому, что функция используется как callback
    в chord и получает результирующее значение от предыдущих задач, которое
    здесь не требуется.

    Returns:
        int: Количество запущенных задач публикации.
    """
    redis = get_sync_redis()
    generated_keys = redis.keys("news:generated:*")

    if not generated_keys:
        print("Нет сгенерированных постов для публикации")
        return 0

    print(f"Публикация запущена для {len(generated_keys)} постов")

    tasks = [
        publish_to_telegram_task.s(
            key.decode("utf-8") if isinstance(key, bytes) else key
        )
        for key in generated_keys
    ]

    group(tasks).apply_async()
    return len(generated_keys)


# --- Celery задача для Beat ---
@shared_task
def run_pipeline_task():
    """Celery task для запуска пайплайна вручную через планировщик (Beat).

    Вызывает `start_pipeline()` и не возвращает значимых значений.
    """
    start_pipeline()
