from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse

from authentication.models import MemberProfile


class SuspensionCheckMiddleware:
    """Redirect suspended members to the Facebook-style appeal checkpoint."""

    ALLOWED_PREFIXES = (
        "/administration/suspended/",
        "/auth/logout/",
        "/static/",
        "/media/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user and user.is_authenticated and not user.is_staff and not user.is_superuser:
            path = request.path
            if not any(path.startswith(prefix) for prefix in self.ALLOWED_PREFIXES):
                is_suspended = MemberProfile.objects.filter(
                    user=user, is_suspended=True
                ).exists()
                if is_suspended:
                    checkpoint_url = reverse("administration:suspended_checkpoint")
                    is_ajax = (
                        request.headers.get("X-Requested-With") == "XMLHttpRequest"
                        or "application/json" in request.headers.get("Accept", "")
                    )
                    if is_ajax:
                        return JsonResponse(
                            {
                                "error": "Your account has been suspended. Please submit an appeal.",
                                "redirect": checkpoint_url,
                            },
                            status=403,
                        )
                    return redirect(checkpoint_url)

        return self.get_response(request)
