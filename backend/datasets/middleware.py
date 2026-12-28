import logging
import time
import uuid

from django.conf import settings
from django.db import OperationalError
from django.http import JsonResponse
from rest_framework.exceptions import Throttled

from .limits import check_request
from .upload_handlers import BoundedUploadHandler

logger = logging.getLogger("datasleuth")


class LocalAPIGuard:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            response = self.handle(request)
        except OperationalError:
            logger.warning("Database unavailable during request guard")
            response = JsonResponse(
                {
                    "detail": "The service is temporarily unavailable. Please retry shortly."
                },
                status=503,
            )
        if request.path.startswith("/api/"):
            response["Cache-Control"] = "no-store"
        response["X-Content-Type-Options"] = "nosniff"
        response["Referrer-Policy"] = "no-referrer"
        response["X-Frame-Options"] = "DENY"
        response["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if not settings.DEBUG:
            response["Content-Security-Policy"] = (
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data:; connect-src 'self'; font-src 'self'; "
                "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
            )
        return response

    def handle(self, request):
        if request.path.startswith("/api/"):
            try:
                check_request(request)
            except Throttled as exc:
                response = JsonResponse({"detail": str(exc.detail)}, status=429)
                response["Retry-After"] = str(exc.wait)
                return response
            started = time.perf_counter()
            job_id = uuid.uuid4().hex
            if request.method not in ("GET", "HEAD", "OPTIONS"):
                origin = request.headers.get("Origin")
                if request.headers.get("Sec-Fetch-Site") == "cross-site" or (
                    origin and origin != f"{request.scheme}://{request.get_host()}"
                ):
                    return JsonResponse(
                        {"detail": "Cross-origin requests are not allowed."}, status=403
                    )
                try:
                    length = int(request.META.get("CONTENT_LENGTH") or 0)
                except ValueError:
                    return JsonResponse({"detail": "Invalid request size."}, status=400)
                if length > settings.MAX_UPLOAD_BYTES + 65536:
                    return JsonResponse(
                        {"detail": "Request exceeds the configured upload limit."},
                        status=413,
                    )
                if request.path == "/api/datasets/upload/":
                    request.upload_handlers.insert(0, BoundedUploadHandler(request))
            response = self.get_response(request)
            match = request.resolver_match
            logger.info(
                "job_id=%s dataset_id=%s stage=%s duration_ms=%.1f status=%s",
                job_id,
                match.kwargs.get("dataset_id", "-") if match else "-",
                match.func.__name__ if match else "routing",
                (time.perf_counter() - started) * 1000,
                response.status_code,
            )
            response["X-Request-ID"] = job_id
            response["Cache-Control"] = "no-store"
            response["X-Content-Type-Options"] = "nosniff"
            return response
        return self.get_response(request)
