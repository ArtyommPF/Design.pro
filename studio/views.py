from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.cache import never_cache
from django.views.generic import CreateView, ListView
from django.views.generic import CreateView, DeleteView, ListView

from .forms import RegistrationForm, RequestForm
from .models import DesignRequest, Profile


def home(request):
    status = DesignRequest.Status
    projects = (
        DesignRequest.objects.filter(status=status.DONE)
        .select_related("category")
        .order_by("-created_at", "-pk")[:4]
    )
    in_progress = DesignRequest.objects.filter(status=status.IN_PROGRESS).count()

    return render(request, "studio/home.html", {
        "projects": projects,
        "in_progress": in_progress,
    })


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


class RequestListView(LoginRequiredMixin, ListView):
    template_name = "studio/request_list.html"
    context_object_name = "projects"

    def get_queryset(self):
        self.selected = self.request.GET.get("status", "")
        if self.selected not in DesignRequest.Status.values:
            self.selected = ""

        projects = DesignRequest.objects.filter(owner=self.request.user).select_related("category")
        if self.selected:
            projects = projects.filter(status=self.selected)
        return projects

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            selected=self.selected,
            statuses=DesignRequest.Status.choices,
            **kwargs,
        )


class RequestCreateView(LoginRequiredMixin, CreateView):
    form_class = RequestForm
    template_name = "studio/form.html"
    success_url = reverse_lazy("request-list")
    extra_context = {"heading": "Новая заявка", "submit": "Отправить заявку"}

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


@never_cache
def project_image(request, filename):
    if filename.startswith("rooms/"):
        if not request.user.is_authenticated:
            raise Http404

        projects = DesignRequest.objects.all()
        if not request.user.is_superuser:
            projects = projects.filter(owner=request.user)

        project = get_object_or_404(projects, room_image=filename)
        image = project.room_image
    else:
        project = get_object_or_404(
            DesignRequest,
            design_image=filename,
            status=DesignRequest.Status.DONE,
        )
        image = project.design_image

    try:
        return FileResponse(image.open("rb"))
    except FileNotFoundError as error:
        raise Http404 from error

class RequestDeleteView(LoginRequiredMixin, DeleteView):
    template_name = "studio/request_confirm_delete.html"
    success_url = reverse_lazy("request-list")
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return DesignRequest.objects.filter(
            owner=self.request.user,
            status=DesignRequest.Status.NEW,
        )

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)