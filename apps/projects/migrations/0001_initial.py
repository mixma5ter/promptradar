import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Project",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, verbose_name="Название")),
                ("domain", models.CharField(help_text='Например: "example.ru" — без https:// и слэшей', max_length=255, verbose_name="Домен")),
                ("business_description", models.TextField(help_text="Чем занимаетесь — на основе этого формируются промпты", verbose_name="Описание бизнеса")),
                ("competitors", models.CharField(blank=True, default="", help_text='Например: "конкурент1.рф, конкурент2.com"', max_length=500, verbose_name="Конкуренты (через запятую)")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("owner", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="projects", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="Prompt",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField(verbose_name="Текст промпта")),
                ("is_active", models.BooleanField(default=True, verbose_name="Активен")),
                ("project", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="prompts", to="projects.project")),
            ],
            options={
                "ordering": ["id"],
            },
        ),
    ]
