from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.billing.limits import can_add_project, can_add_prompt, can_run_checks
from apps.checks.services import project_score, run_project_checks

from .forms import ProjectForm, PromptForm
from .models import Project, Prompt
from .services import generate_prompts


@login_required
def dashboard(request):
    items = [(project, project_score(project)) for project in request.user.projects.all()]
    return render(
        request,
        "dashboard.html",
        {
            "items": items,
            "can_add": can_add_project(request.user),
        },
    )


@login_required
def project_create(request):
    if not can_add_project(request.user):
        messages.warning(request, "На вашем тарифе достигнут лимит проектов. Обновите подписку.")
        return redirect("dashboard")
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            generate_prompts(project)
            messages.success(request, "Проект создан. Мы предложили стартовые промпты — поправьте их под себя.")
            return redirect("projects:project_detail", pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, "project_form.html", {"form": form, "title": "Новый проект"})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)

    if request.method == "POST" and request.POST.get("action") == "run_checks":
        allowed, remaining, limit = can_run_checks(project)
        if not allowed:
            messages.warning(
                request,
                f"Дневной лимит проверок исчерпан ({limit} из {limit}). "
                "Новые проверки станут доступны завтра.",
            )
            return redirect("projects:project_detail", pk=pk)
        runs = run_project_checks(project)
        messages.success(
            request,
            f"Выполнено проверок: {len(runs)}. "
            f"Осталось проверок на сегодня: {remaining - 1} из {limit}.",
        )
        return redirect("projects:project_detail", pk=pk)

    score = project_score(project)
    runs = project.runs.select_related("prompt", "result").order_by("-created_at")[:30]

    allowed, remaining, limit = can_run_checks(project)   # ← вычисляем для шаблона

    return render(
        request,
        "project_detail.html",
        {
            "project": project,
            "score": score,
            "runs": runs,
            "prompt_form": PromptForm(),
            "can_add_prompt": can_add_prompt(project),
            "remaining": remaining,   # ← добавили сюда
            "limit": limit,           # ← и это заодно
        },
    )


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Проект обновлён.")
            return redirect("projects:project_detail", pk=pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, "project_form.html", {"form": form, "title": f"Правка: {project.name}"})


@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if request.method == "POST":
        project.delete()
        messages.success(request, "Проект удалён.")
        return redirect("dashboard")
    return render(request, "confirm_delete.html", {"object": project, "title": "Удалить проект"})


@login_required
def prompt_create(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if not can_add_prompt(project):
        messages.warning(request, "Достигнут лимит промптов на вашем тарифе.")
        return redirect("projects:project_detail", pk=pk)
    if request.method == "POST":
        form = PromptForm(request.POST)
        if form.is_valid():
            prompt = form.save(commit=False)
            prompt.project = project
            prompt.save()
            messages.success(request, "Промпт добавлен. Запустите проверку, чтобы увидеть результат.")
            return redirect("projects:project_detail", pk=pk)
    else:
        form = PromptForm()
    return render(request, "prompt_form.html", {"form": form, "project": project, "title": "Новый промпт"})


@login_required
def prompt_edit(request, pk, prompt_pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    prompt = get_object_or_404(Prompt, pk=prompt_pk, project=project)
    if request.method == "POST":
        form = PromptForm(request.POST, instance=prompt)
        if form.is_valid():
            form.save()
            messages.success(request, "Промпт обновлён.")
            return redirect("projects:project_detail", pk=pk)
    else:
        form = PromptForm(instance=prompt)
    return render(request, "prompt_form.html", {"form": form, "project": project, "title": "Правка промпта"})


@login_required
def prompt_delete(request, pk, prompt_pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    prompt = get_object_or_404(Prompt, pk=prompt_pk, project=project)
    if request.method == "POST":
        prompt.delete()
        messages.success(request, "Промпт удалён.")
    return redirect("projects:project_detail", pk=pk)


def home(request):
    """Неавторизованным — «Как это работает», авторизованным — список проектов."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "how_it_works.html")


def how_it_works(request):
    return render(request, "how_it_works.html")


def faq(request):
    return render(request, "faq.html")

