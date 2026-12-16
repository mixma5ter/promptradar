# Celery должен инициализироваться при загрузке Django,
# чтобы регистрировались задачи приложений.
from .celery import app as celery_app

__all__ = ("celery_app",)
