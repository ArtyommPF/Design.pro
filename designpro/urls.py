from django.urls import path

from studio.admin import studio_admin

urlpatterns = [
    path("superadmin/", studio_admin.urls),
]