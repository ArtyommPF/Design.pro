from django.contrib import admin

from .models import Category


class StudioAdminSite(admin.AdminSite):
    site_header = "Администрирование Design.pro"

    def has_permission(self, request):
        return super().has_permission(request) and request.user.is_superuser


studio_admin = StudioAdminSite(name="admin")
studio_admin.register(Category)