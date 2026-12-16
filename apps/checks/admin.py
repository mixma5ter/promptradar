from django.contrib import admin

from .models import CheckResult, CheckRun


class CheckResultInline(admin.StackedInline):
    model = CheckResult
    can_delete = False


@admin.register(CheckRun)
class CheckRunAdmin(admin.ModelAdmin):
    list_display = ("project", "prompt", "engine", "status", "created_at")
    list_filter = ("engine", "status")
    inlines = [CheckResultInline]
