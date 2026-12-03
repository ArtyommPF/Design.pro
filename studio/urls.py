from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path(
        "login/",
        LoginView.as_view(
            authentication_form=LoginForm,
            template_name="studio/form.html",
            extra_context={"heading": "Вход", "submit": "Войти"},
        ),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("requests/", views.request_list, name="request-list"),
]