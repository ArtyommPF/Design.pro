from django.urls import include, path

from studio.admin import studio_admin

urlpatterns = [
    path("superadmin/", studio_admin.urls),
    path("", include("studio.urls")),
]