from unicodedata import name
from pathlib import Path
from .models import DesignRequest

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]

class LoginForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Неверный логин или пароль.",
    }


class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(label="ФИО", max_length=150, strip=False)
    username = forms.RegexField(
        label="Логин",
        regex=r"^[A-Za-z-]+\Z",
        max_length=150,
        strip=False,
        error_messages={"invalid": "Используйте только латинские буквы и дефис."},
    )
    email = forms.EmailField(label="Email")
    consent = forms.BooleanField(label="Согласен на обработку персональных данных")
    field_order = ["full_name", "username", "email", "password1", "password2", "consent"]

    class Meta:
        model = User
        fields = ["username", "email"]

    def clean_full_name(self):
        full_name = self.cleaned_data["full_name"]
        letters = [letter for letter in full_name if letter not in " -"]
        if not letters or any(
            not letter.isalpha() or not name(letter, "").startswith("CYRILLIC")
            for letter in letters
        ):
            raise forms.ValidationError("ФИО может содержать только кириллицу, дефис и пробелы.")
        return full_name

class RequestForm(forms.ModelForm):
    class Meta:
        model = DesignRequest
        fields = ["title", "description", "category", "room_image"]

    def clean_room_image(self):
        image = self.cleaned_data["room_image"]
        formats = {
            ".jpg": "JPEG",
            ".jpeg": "JPEG",
            ".png": "PNG",
            ".bmp": "BMP",
        }

        if image.size > 2 * 1024 * 1024:
            raise forms.ValidationError("Размер файла должен быть не больше 2 МБ.")

        extension = Path(image.name).suffix.lower()
        if formats.get(extension) != image.image.format:
            raise forms.ValidationError("Загрузите изображение JPG, JPEG, PNG или BMP.")

        return image

class RequestStatusForm(forms.ModelForm):
    status = forms.ChoiceField(
        label="Новый статус",
        choices=[
            ("", "Выберите статус"),
            (DesignRequest.Status.IN_PROGRESS, "Принято в работу"),
            (DesignRequest.Status.DONE, "Выполнено"),
        ],
    )

    class Meta:
        model = DesignRequest
        fields = ["status", "comment", "design_image"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.status != DesignRequest.Status.NEW:
            self.fields['status'].disabled = True

    def clean(self):
        data = super().clean()
        status = data.get("status")

        if status == DesignRequest.Status.IN_PROGRESS and not data.get("comment"):
            self.add_error("comment", "Укажите комментарий.")

        if status == DesignRequest.Status.DONE and not data.get("design_image"):
            self.add_error("design_image", "Загрузите готовый дизайн.")

        return data