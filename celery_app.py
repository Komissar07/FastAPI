"""Конфигурация Celery-приложения и расписание Beat.

Здесь создаётся глобальный объект `celery_app` с настройками broker/backend
и списком модулей с задачами, которые нужно импортировать.
"""

from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "news_parser",
    broker=settings.redis_url,  # redis://localhost:6379/0
    backend=settings.redis_url,
    include=[
        # сюда будем добавлять задачи
        "app.tasks.parse_sites",
        "app.tasks.parse_tg",
        "app.tasks.filter",
        "app.tasks.generate",
        "app.tasks.publish",
        "app.tasks.run_pipeline",
    ],

)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

celery_app.conf.beat_schedule = {
    "run-pipeline-every-30-minute": {
        "task": "app.tasks.run_pipeline.run_pipeline_task",
        "schedule": crontab(minute="*/30"),  # запуск каждые полчаса
    },
}
