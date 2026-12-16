from django.contrib import admin

from .models import Project, Prompt


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "domain", "owner", "created_at")
    search_fields = ("name", "domain")


@admin.register(Prompt)
class PromptAdmin(admin.ModelAdmin):
    list_display = ("project", "is_active")
    list_filter = ("is_active",)
