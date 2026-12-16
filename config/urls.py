from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from apps.accounts import views as accounts_views
from apps.projects import views as project_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/register/", accounts_views.register, name="register"),
    path("accounts/activate/<str:token>/", accounts_views.activate, name="activate"),
    path("accounts/", include("django.contrib.auth.urls")),

    path("", project_views.home, name="home"),
    path("how-it-works/", project_views.how_it_works, name="how_it_works"),
    path("faq/", project_views.faq, name="faq"),
    path("dashboard/", project_views.dashboard, name="dashboard"),

    path("projects/", include("apps.projects.urls")),

    path("contacts/", TemplateView.as_view(template_name="contacts.html"), name="contacts"),
]
