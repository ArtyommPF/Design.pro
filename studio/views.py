from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import RegistrationForm
from .models import Profile


def home(request):
    return render(request, "studio/home.html")


@transaction.atomic
def register(request):
    if request.user.is_authenticated:
        return redirect("request-list")

    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        user = form.save()
        Profile.objects.create(user=user, full_name=form.cleaned_data["full_name"])
        return redirect("login")

    return render(request, "studio/form.html", {
        "form": form,
        "heading": "Регистрация",
        "submit": "Зарегистрироваться",
    })


@login_required
def request_list(request):
    return render(request, "studio/request_list.html")