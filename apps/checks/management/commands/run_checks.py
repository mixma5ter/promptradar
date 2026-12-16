from django.core.management.base import BaseCommand

from apps.checks.services import project_score, run_project_checks
from apps.projects.models import Project


class Command(BaseCommand):
    help = "Запускает проверки всех проектов вручную (альтернатива Celery — можно вызывать по cron)."

    def add_arguments(self, parser):
        parser.add_argument("--project", type=int, help="ID конкретного проекта")

    def handle(self, *args, **options):
        qs = Project.objects.select_related("owner").all()
        if options["project"]:
            qs = qs.filter(pk=options["project"])
        for project in qs:
            runs = run_project_checks(project)
            score = project_score(project)
            score_text = f"{score['score']}%" if score else "нет данных"
            self.stdout.write(self.style.SUCCESS(
                f"{project.domain}: выполнено {len(runs)} проверок, видимость {score_text}"
            ))
