from unicodedata import name

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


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