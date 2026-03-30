"""Запуск Celery worker — точка входа для процесса воркера.

Импортирует объект `celery_app`, чтобы Celery мог обнаружить зарегистрированные
таски в модулях `app.tasks`.
"""

# чтобы Celery увидел задачи
import app.tasks.parse_sites  # noqa
from celery_app import celery_app
