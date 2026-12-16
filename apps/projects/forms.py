from django import forms

from .models import Project, Prompt


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "domain", "business_description", "competitors"]
        labels = {
            "name": "Название проекта",
            "domain": "Домен сайта",
            "business_description": "Описание бизнеса",
            "competitors": "Конкуренты (через запятую)",
        }
        widgets = {
            "business_description": forms.Textarea(attrs={"rows": 3}),
        }


class PromptForm(forms.ModelForm):
    class Meta:
        model = Prompt
        fields = ["text"]
        labels = {"text": "Текст промпта"}
        widgets = {"text": forms.Textarea(attrs={"rows": 2})}
