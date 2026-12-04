from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.cache import never_cache
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import RegistrationForm, RequestForm, RequestStatusForm, CategoryForm
from .models import DesignRequest, Profile, Category
from django.shortcuts import redirect


def home(request):
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('admin-request-list')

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

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin-request-list')
        return super().dispatch(request, *args, **kwargs)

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

class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

class AdminRequestListView(AdminRequiredMixin, ListView):
    model = DesignRequest
    template_name = 'studio/admin_requests.html'
    context_object_name = 'requests'

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = DesignRequest.Status.choices
        context['selected_status'] = self.request.GET.get('status', '')
        return context

class AdminRequestUpdateView(AdminRequiredMixin, UpdateView):
    model = DesignRequest
    form_class = RequestStatusForm
    template_name = 'studio/admin_request_form.html'
    success_url = reverse_lazy('admin-request-list')

    def form_valid(self, form):
        return super().form_valid(form)

class CategoryListView(AdminRequiredMixin, ListView):
    model = Category
    template_name = 'studio/category_list.html'
    context_object_name = 'categories'

class CategoryCreateView(AdminRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'studio/form.html'
    success_url = reverse_lazy('category-list')
    extra_context = {"heading": "Добавить категорию", "submit": "Создать"}

class CategoryDeleteView(AdminRequiredMixin, DeleteView):
    model = Category
    template_name = 'studio/request_confirm_delete.html'
    success_url = reverse_lazy('category-list')
    http_method_names = ["get", "post", "head", "options"]