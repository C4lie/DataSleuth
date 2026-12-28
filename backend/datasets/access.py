import uuid
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from rest_framework.authentication import BaseAuthentication, SessionAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import BasePermission

from .models import Dataset


class VisitorAuthentication(BaseAuthentication):
    def authenticate(self, request):
        if not settings.PUBLIC_MODE:
            return None
        try:
            owner = uuid.UUID(request.session["visitor"])
        except (KeyError, ValueError, TypeError) as exc:
            raise AuthenticationFailed(
                "Start a browser session before continuing."
            ) from exc
        SessionAuthentication().enforce_csrf(request)
        return AnonymousUser(), owner


class VisitorPermission(BasePermission):
    def has_permission(self, request, view):
        return not settings.PUBLIC_MODE or isinstance(request.auth, uuid.UUID)


def dataset_queryset(request):
    datasets = Dataset.objects.select_related("latest_version")
    if settings.PUBLIC_MODE:
        datasets = datasets.filter(
            owner=request.auth,
            created_at__gt=timezone.now()
            - timedelta(seconds=settings.DATASET_TTL_SECONDS),
        )
    return datasets
