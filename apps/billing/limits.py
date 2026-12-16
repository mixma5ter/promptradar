from django.utils import timezone

from apps.billing.plans import PLANS


def runs_used_today(project):
    """Сколько ранов проект уже сделал с начала текущих суток."""
    midnight = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return project.runs.filter(created_at__gte=midnight).count()


def can_run_checks(project):
    """Возвращает (можно_ли, осталось, дневной_лимит)."""
    plan = PLANS[plan_of(project.owner)]
    limit = plan["runs_per_day"]
    used = runs_used_today(project)
    return used < limit, max(limit - used, 0), limit


def plan_of(user):
    """Тариф пользователя (по умолчанию — free)."""
    profile = getattr(user, "profile", None)
    return getattr(profile, "plan", "free")


def plan_info(user):
    return PLANS[plan_of(user)]


def can_add_project(user):
    return user.projects.count() < plan_info(user)["max_projects"]


def can_add_prompt(project):
    limit = plan_info(project.owner)["max_prompts"]
    return project.prompts.count() < limit
