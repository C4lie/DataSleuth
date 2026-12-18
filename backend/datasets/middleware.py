"""Local browser origin protection and an early request-size bound."""

from django.conf import settings
from django.http import JsonResponse
from .upload_handlers import BoundedUploadHandler
import logging
import time
import uuid

logger = logging.getLogger("datasleuth")


class LocalAPIGuard:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/api/"):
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
            response["Referrer-Policy"] = "same-origin"
            return response
        return self.get_response(request)
