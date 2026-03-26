from celery import group, chain

from celery_app import celery_app
from app.tasks.parse_sites import parse_site_task
from app.tasks.parse_tg import parse_tg_task
from app.tasks.filter import filter_posts_task
from app.tasks.generate import generate_post_task
from app.tasks.publish import post_to_channel_task
from app.redis_sync import get_sync_redis


def get_all_sites_names():
    redis = get_sync_redis()
    keys = redis.keys("site_sources:*")
    return [
        key.split(":")[1]
        for key in keys
    ]


def get_all_tg_names():
    redis = get_sync_redis()
    keys = redis.keys("tg_sources:*")
    return [
        key.split(":")[1]
        for key in keys
    ]


def main():
    # --- Парсинг -----------------------------------------------------
    source_site_names = get_all_sites_names()
    source_tg_names = get_all_tg_names()

    if not (source_site_names or source_tg_names):
        print("Нет источников")
        return

    parse_group = group(
        [parse_site_task.s(source_name=name) for name in source_site_names] +
        [parse_tg_task.s(source_name=name) for name in source_tg_names]
    )

    result = parse_group.apply_async()

    print("Задачи запущены. Ждём результата...")

    total = result.get(timeout=300)  # ждём завершения всех
    print(f"Результаты: {total}")
    print(f'Всего сохранено "сырых" постов: {sum(total)}')

    # --- Фильтрация --------------------------------------------------
    filter_result = filter_posts_task.apply_async()
    print("Фильтрация запущена. Ждём результата...")

    filtered_count = filter_result.get(timeout=180)
    print(f"Отфильтровано: {filtered_count}")

    # --- Запуск генерации постов -------------------------------------
    redis = get_sync_redis()
    filtered_keys = redis.keys("news:filtered:*")

    if not filtered_keys:
        print("Нет отфильтрованных новостей для генерации")
    else:
        print(f"Найдено отфильтрованных новостей: {len(filtered_keys)}")
        generate_group = group(
            generate_post_task.s(
                key.decode("utf-8") if isinstance(key, bytes) else key
            )
            for key in filtered_keys
        )

        try:
            gen_counts = generate_group.apply_async().get(timeout=600)
            total_generated = sum(x or 0 for x in gen_counts)
            print(f"Генерация завершена. Успешно сгенерировано: {total_generated}")
        except Exception as e:
            print(f"Ошибка при генерации: {type(e).__name__}: {e}")

        # --- Запуск публикации постов -------------------------------------
        generated_keys = redis.keys("news:generated:*")

        if not generated_keys:
            print("Нет сгенерированных новостей для публикации")
        else:
            print(f"Найдено сгенерированных новостей: {len(generated_keys)}")
            publish_group = group(
                post_to_channel_task.s(
                    key.decode("utf-8") if isinstance(key, bytes) else key
                )
                for key in generated_keys
            )

            try:
                pub_counts = publish_group.apply_async().get(timeout=600)
                total_published = sum(x or 0 for x in pub_counts)
                print(f"Публикация завершена. Успешно опубликовано: {total_published}")
            except Exception as e:
                print(f"Ошибка при публикации: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
