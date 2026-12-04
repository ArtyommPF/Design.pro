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
    path("requests/", views.RequestListView.as_view(), name="request-list"),
    path("requests/new/", views.RequestCreateView.as_view(), name="request-create"),
    path("media/<path:filename>", views.project_image, name="project-image"),
    path("requests/<int:pk>/delete/", views.RequestDeleteView.as_view(), name="request-delete"),
    path('admin-panel/', views.AdminRequestListView.as_view(), name='admin-request-list'),
    path('admin-panel/<int:pk>/edit/', views.AdminRequestUpdateView.as_view(), name='admin-request-edit'),
    path('admin-panel/categories/', views.CategoryListView.as_view(), name='category-list'),
    path('admin-panel/categories/create/', views.CategoryCreateView.as_view(), name='category-create'),
    path('admin-panel/categories/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='category-delete'),
]