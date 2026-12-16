from celery import shared_task

from .services import send_weekly_reports as send_weekly_reports_service


@shared_task
def send_weekly_reports_task():
    """Задача Celery Beat: понедельник, 09:00 — рассылка отчётов."""
    return send_weekly_reports_service()
