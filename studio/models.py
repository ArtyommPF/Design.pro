from django.conf import settings
from django.db import models, transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver


class Category(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class DesignRequest(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        IN_PROGRESS = "in_progress", "Принято в работу"
        DONE = "done", "Выполнено"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField("Название", max_length=120)
    description = models.TextField("Описание", max_length=3000)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    room_image = models.ImageField("Фото или план помещения", upload_to="rooms/")
    design_image = models.ImageField("Готовый дизайн", upload_to="designs/", blank=True)
    comment = models.TextField("Комментарий", blank=True, max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["-created_at", "-pk"]


@receiver(post_delete, sender=DesignRequest)
def delete_request_images(sender, instance, using, **kwargs):
    for image in (instance.room_image, instance.design_image):
        if image:
            transaction.on_commit(
                lambda storage=image.storage, filename=image.name: storage.delete(filename),
                using=using,
            )

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=150)
    consent_at = models.DateTimeField(auto_now_add=True)