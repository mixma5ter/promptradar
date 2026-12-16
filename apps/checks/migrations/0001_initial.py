import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("projects", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="CheckRun",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("engine", models.CharField(max_length=32)),
                ("status", models.CharField(choices=[("pending", "Ожидает"), ("ok", "Готово"), ("error", "Ошибка")], default="pending", max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("project", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="runs", to="projects.project")),
                ("prompt", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="runs", to="projects.prompt")),
            ],
            options={
                "ordering": ["-created_at"],
                "verbose_name_plural": "Check runs",
            },
        ),
        migrations.CreateModel(
            name="CheckResult",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("response_text", models.TextField(blank=True, default="")),
                ("brand_mentioned", models.BooleanField(default=False)),
                ("brand_cited", models.BooleanField(default=False)),
                ("cited_url", models.URLField(blank=True, default="")),
                ("competitors_mentioned", models.JSONField(blank=True, default=list)),
                ("sentiment", models.CharField(blank=True, default="", max_length=12)),
                ("raw_analysis", models.JSONField(blank=True, default=dict)),
                ("error_message", models.TextField(blank=True, default="")),
                ("run", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="result", to="checks.checkrun")),
            ],
        ),
    ]
