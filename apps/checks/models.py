from django.db import models

from apps.projects.models import Project, Prompt


class CheckRun(models.Model):
    """Один запуск одной проверки: проект x промпт x движок."""

    STATUS_CHOICES = [
        ("pending", "Ожидает"),
        ("ok", "Готово"),
        ("error", "Ошибка"),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="runs")
    prompt = models.ForeignKey(Prompt, on_delete=models.SET_NULL, null=True, blank=True, related_name="runs")
    engine = models.CharField(max_length=32)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Check runs"

    def __str__(self):
        return f"{self.project_id} / {self.engine} / run #{self.pk}"


class CheckResult(models.Model):
    """Результат одного прогона: текст ответа + разбор."""

    run = models.OneToOneField(CheckRun, on_delete=models.CASCADE, related_name="result")
    response_text = models.TextField(blank=True, default="")
    brand_mentioned = models.BooleanField(default=False)
    brand_cited = models.BooleanField(default=False)
    cited_url = models.URLField(blank=True, default="")
    competitors_mentioned = models.JSONField(default=list, blank=True)
    sentiment = models.CharField(max_length=12, blank=True, default="")
    raw_analysis = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, default="")

    def __str__(self):
        return f"result for run #{self.run_id}"
