"""Запуск Celery worker — точка входа для процесса воркера.

Импортирует объект `celery_app`, чтобы Celery мог обнаружить зарегистрированные
таски в модулях `app.tasks`.
"""

from celery_app import celery_app

# чтобы Celery увидел задачи
import app.tasks.parse_sites  # noqa
