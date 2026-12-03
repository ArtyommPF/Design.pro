from django.contrib import admin
from .forms import RequestStatusForm
from .models import Category, DesignRequest


class StudioAdminSite(admin.AdminSite):
    site_header = "Администрирование Design.pro"

    def has_permission(self, request):
        return super().has_permission(request) and request.user.is_superuser


studio_admin = StudioAdminSite(name="admin")
studio_admin.register(Category)


@admin.register(DesignRequest, site=studio_admin)
class DesignRequestAdmin(admin.ModelAdmin):
    form = RequestStatusForm
    list_display = ("title", "owner", "category", "status", "created_at")
    list_filter = ("status", "category")

    # Эти поля всегда только для чтения (их нельзя менять в админке)
    readonly_fields = ("owner", "title", "description", "category", "room_image", "created_at")

    def has_add_permission(self, request):
        return False

    # Убираем ограничение, чтобы админ мог менять статус любой заявки
    # (кроме тех, что уже "Выполнено" - это обработаем ниже)

    def get_readonly_fields(self, request, obj=None):
        # Если объект существует и его статус уже "Выполнено"
        if obj and obj.status == DesignRequest.Status.DONE:
            # Делаем все поля только для чтения, включая статус
            return self.readonly_fields + ("status", "comment", "design_image")
        # Иначе возвращаем стандартный список readonly
        return self.readonly_fields