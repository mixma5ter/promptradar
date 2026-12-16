from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("new/", views.project_create, name="project_create"),
    path("<int:pk>/", views.project_detail, name="project_detail"),
    path("<int:pk>/edit/", views.project_edit, name="project_edit"),
    path("<int:pk>/delete/", views.project_delete, name="project_delete"),
    path("<int:pk>/prompts/new/", views.prompt_create, name="prompt_create"),
    path("<int:pk>/prompts/<int:prompt_pk>/edit/", views.prompt_edit, name="prompt_edit"),
    path("<int:pk>/prompts/<int:prompt_pk>/delete/", views.prompt_delete, name="prompt_delete"),
]
