from django.core.management.base import BaseCommand

from apps.reports.services import send_weekly_reports


class Command(BaseCommand):
    help = "Отправляет еженедельные отчёты всем пользователям (альтернатива Celery — можно вызывать по cron)."

    def handle(self, *args, **options):
        sent = send_weekly_reports()
        self.stdout.write(self.style.SUCCESS(f"Отправлено отчётов: {sent}"))
