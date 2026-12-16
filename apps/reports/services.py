"""Сборка и отправка еженедельных отчётов на почту."""
import logging

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone

from apps.checks.services import project_score
from apps.projects.models import Project

logger = logging.getLogger(__name__)


def build_report_context(project):
    score = project_score(project)
    recent_runs = project.runs.select_related("prompt", "result").order_by("-created_at")[:10]
    findings = []
    for run in recent_runs:
        if not hasattr(run, "result") or not run.prompt:
            continue
        findings.append({
            "prompt": run.prompt.text,
            "engine": run.engine,
            "mentioned": run.result.brand_mentioned,
            "cited": run.result.brand_cited,
            "competitors": ", ".join(run.result.competitors_mentioned) or "—",
            "error": run.result.error_message,
        })
    return {
        "project": project,
        "score": score,
        "findings": findings,
        "generated_at": timezone.now(),
    }


def send_report_for_project(project):
    owner = project.owner
    if not owner.email:
        logger.info("У пользователя %s нет email — отчёт не отправлен", owner)
        return False

    context = build_report_context(project)
    subject = f"PromptRadar: еженедельный отчёт по {project.name}"
    text = render_to_string("reports/weekly_email.txt", context)
    html = render_to_string("reports/weekly_email.html", context)

    message = EmailMultiAlternatives(subject, text, to=[owner.email])
    message.attach_alternative(html, "text/html")
    message.send()
    return True


def send_weekly_reports():
    """Отправляет отчёты всем проектам. Возвращает число отправленных писем."""
    sent = 0
    for project in Project.objects.select_related("owner").all():
        try:
            if send_report_for_project(project):
                sent += 1
        except Exception:
            logger.exception("Не удалось отправить отчёт для проекта %s", project.pk)
    return sent
