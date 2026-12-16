from django.conf import settings
from django.db import models


class Project(models.Model):
    """Отслеживаемый сайт (бизнес клиента)."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects",
    )
    name = models.CharField("Название", max_length=120)
    domain = models.CharField(
        "Домен",
        max_length=255,
        help_text='Например: "example.ru" — без https:// и слэшей',
    )
    business_description = models.TextField(
        "Описание бизнеса",
        help_text="Чем занимаетесь — на основе этого формируются промпты",
    )
    competitors = models.CharField(
        "Конкуренты (через запятую)",
        max_length=500,
        blank=True,
        default="",
        help_text='Например: "конкурент1.рф, конкурент2.com"',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.domain})"

    @property
    def competitor_list(self):
        return [c.strip() for c in self.competitors.split(",") if c.strip()]

    @property
    def brand_name(self):
        """Имя бренда из домена: www.stroy-master.ru -> stroy-master."""
        host = self.domain.replace("https://", "").replace("http://", "")
        host = host.strip("/").split("/")[0]
        if host.startswith("www."):
            host = host[4:]
        return host.split(".")[0] if host else self.domain


class Prompt(models.Model):
    """Вопрос, который мы задаём нейросетям от имени клиента."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="prompts")
    text = models.TextField("Текст промпта")
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.text[:80]
