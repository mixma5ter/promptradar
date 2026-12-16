from celery import shared_task
from django.conf import settings

from apps.projects.models import Project

from .services import create_runs, execute_run, should_run_now


@shared_task(bind=True, max_retries=3, default_retry_delay=120)
def execute_run_task(self, run_id):
    from .models import CheckRun

    run = CheckRun.objects.select_related("project", "prompt").get(pk=run_id)
    execute_run(run)


@shared_task
def schedule_weekly_checks():
    """Понедельник утром: нарезает раны на неделю и ставит их в очередь."""
    for project in Project.objects.select_related("owner").all():
        if not should_run_now(project):
            continue
        runs = create_runs(project)
        for run in runs:
            if settings.CELERY_TASK_ALWAYS_EAGER:
                execute_run(run)
            else:
                execute_run_task.delay(run.id)
