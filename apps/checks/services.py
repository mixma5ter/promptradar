"""Бизнес-логика: создание ранов, выполнение проверок, подсчёт score."""
from django.utils import timezone

from apps.billing.limits import plan_of
from apps.billing.plans import PLANS
from apps.engines.analysis import analyze_response
from apps.engines.registry import get_engine

from .models import CheckResult, CheckRun


def engines_for_plan(plan):
    return PLANS.get(plan, PLANS["free"])["engines"]


def create_runs(project):
    """Создаёт раны: каждый активный промпт x каждый движок тарифа."""
    engines = engines_for_plan(plan_of(project.owner))
    runs = [
        CheckRun.objects.create(project=project, prompt=prompt, engine=engine_name)
        for prompt in project.prompts.filter(is_active=True)
        for engine_name in engines
    ]
    return runs


def execute_run(run):
    """Выполняет один ран: спросить движок, проанализировать, сохранить."""
    config = {
        "brand_name": run.project.brand_name,
        "domain": run.project.domain,
        "competitors": run.project.competitor_list,
    }
    try:
        engine = get_engine(run.engine)
        response = engine.ask(run.prompt.text)
        analysis = analyze_response(
            prompt_text=run.prompt.text,
            response_text=response.text,
            brand_name=run.project.brand_name,
            domain=run.project.domain,
            competitors=run.project.competitor_list,
        )
        CheckResult.objects.create(
            run=run,
            response_text=response.text,
            brand_mentioned=bool(analysis.get("brand_mentioned")),
            brand_cited=bool(analysis.get("brand_cited")),
            cited_url=analysis.get("cited_url") or "",
            competitors_mentioned=analysis.get("competitors_mentioned") or [],
            sentiment=analysis.get("sentiment") or "",
            raw_analysis=analysis,
        )
        run.status = "ok"
    except Exception as exc:  # noqa: BLE001 — сохраняем любую ошибку в ран
        run.status = "error"
        CheckResult.objects.create(run=run, error_message=str(exc)[:2000])
    run.save()
    return run


def run_project_checks(project):
    """Полный цикл проверок проекта. Возвращает список ранов."""
    runs = create_runs(project)
    for run in runs:
        execute_run(run)
    return runs


def should_run_now(project):
    """Учитывает частоту проверок по тарифу: free — раз в месяц, остальные — еженедельно."""
    plan = plan_of(project.owner)
    interval_days = PLANS.get(plan, PLANS["free"])["check_interval_days"]
    last_run = project.runs.order_by("-created_at").first()
    if last_run is None:
        return True
    return (timezone.now() - last_run.created_at).days >= interval_days


def project_score(project):
    """Visibility Score: доля последних успешных проверок с упоминанием бренда.

    Возвращает dict со score/mentioned/checked или None, если проверок не было.
    """
    latest = {}
    for run in project.runs.filter(status="ok", prompt__isnull=False).select_related("result", "prompt"):
        key = (run.prompt_id, run.engine)
        if key not in latest or run.created_at > latest[key].created_at:
            latest[key] = run

    results = [run.result for run in latest.values() if hasattr(run, "result")]
    if not results:
        return None
    mentioned = sum(1 for r in results if r.brand_mentioned)
    return {
        "score": round(mentioned / len(results) * 100),
        "mentioned": mentioned,
        "checked": len(results),
    }
