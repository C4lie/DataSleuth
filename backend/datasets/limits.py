import time
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from django.utils.crypto import salted_hmac
from rest_framework.exceptions import Throttled

from .models import RateBucket


def take(scope: str, subject: str, maximum: int) -> None:
    window = int(time.time()) // 60
    key = salted_hmac("rate-limit", f"{scope}:{subject}:{window}").hexdigest()
    with transaction.atomic():
        bucket, _ = RateBucket.objects.get_or_create(
            key=key, defaults={"expires_at": timezone.now() + timedelta(minutes=2)}
        )
        changed = RateBucket.objects.filter(key=bucket.key, count__lt=maximum).update(
            count=F("count") + 1
        )
        if not changed:
            raise Throttled(wait=60 - int(time.time()) % 60)


def check_request(request) -> None:
    if not settings.PUBLIC_MODE:
        return
    take("requests", "global", settings.PUBLIC_REQUESTS_PER_MINUTE)
    RateBucket.objects.filter(expires_at__lt=timezone.now()).delete()
    address = request.META.get("REMOTE_ADDR", "unknown")
    if settings.ON_VERCEL:
        address = (
            request.headers.get("X-Vercel-Forwarded-For", address).split(",")[0].strip()
        )
    take("requests", address, 120)
    if request.path.endswith("/download/"):
        take("downloads", "global", 20)
        take("downloads", address, 5)
    if request.method == "POST":
        take("processing", "global", settings.PUBLIC_PROCESSING_PER_MINUTE)
        take("processing", address, 10)
