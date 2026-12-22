from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import RegistrationForm
from .models import MemberProfile


class SiteLoginView(auth_views.LoginView):
    """Route regular members to Home and staff/superadmins to the Admin Dashboard."""

    template_name = "authentication/login.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        MemberProfile.objects.get_or_create(
            user=self.request.user,
            defaults={"department": "computer-science"},
        )
        return response

    def get_success_url(self):
        redirect_to = self.get_redirect_url()
        if redirect_to:
            return redirect_to
        if self.request.user.is_superuser or self.request.user.is_staff:
            return reverse("administration:dashboard")
        return super().get_success_url()


def register(request):
    if request.user.is_authenticated:
        return redirect("core:home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("core:home")
    return render(request, "authentication/register.html", {"form": form})
