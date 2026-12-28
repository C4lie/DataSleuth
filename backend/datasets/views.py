import secrets
import uuid
from io import BytesIO

from django.conf import settings
from django.http import FileResponse, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from engine.recommender import recommend
from engine.validators import DataError
from reports.exporter import safe_csv
from reports.services import operation_log, summary_report

from . import cleaning_service, services
from .access import dataset_queryset
from .models import DatasetVersion
from .retention import purge_expired
from .serializers import OperationSerializer


@api_view(["GET"])
def dataset_list(request):
    return Response(
        {
            "datasets": [
                services.metadata(d)
                for d in dataset_queryset(request).order_by("-created_at")[:50]
            ]
        }
    )


@api_view(["POST"])
def upload(request):
    if settings.PUBLIC_MODE and request.data.get("consent") != "1":
        raise ValidationError(
            {
                "detail": "Confirm the demo storage and retention notice before uploading."
            }
        )
    if settings.PUBLIC_MODE:
        purge_expired()
    file = request.FILES.get("file")
    if getattr(request._request, "_datasleuth_upload_exceeded", False):
        return Response(
            {"detail": "File exceeds the configured upload-size limit."}, status=413
        )
    if file is None:
        raise ValidationError({"detail": "Select a CSV file to upload."})
    try:
        dataset = services.upload(file, owner=request.auth)
    except DataError as exc:
        raise ValidationError({"detail": str(exc)}) from exc
    return Response(services.metadata(dataset), status=201)


@api_view(["GET"])
def profile(request, dataset_id):
    dataset = get_object_or_404(dataset_queryset(request), id=dataset_id)
    return Response(
        {
            **dataset.latest_version.profile,
            "source_version": str(dataset.latest_version_id),
            "generated_at": dataset.latest_version.created_at.isoformat(),
        }
    )


@api_view(["GET"])
def issues(request, dataset_id):
    dataset = get_object_or_404(dataset_queryset(request), id=dataset_id)
    return Response(
        {
            "findings": dataset.latest_version.findings,
            "source_version": str(dataset.latest_version_id),
        }
    )


@api_view(["GET"])
def recommendations(request, dataset_id):
    dataset = get_object_or_404(dataset_queryset(request), id=dataset_id)
    version = dataset.latest_version
    return Response(
        {
            "recommendations": recommend(version.findings, version.profile),
            "source_version": str(version.id),
        }
    )


def operation_request(request, dataset_id):
    dataset = get_object_or_404(dataset_queryset(request), id=dataset_id)
    serializer = OperationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return dataset, serializer.validated_data


@api_view(["POST"])
def preview_clean(request, dataset_id):
    dataset, data = operation_request(request, dataset_id)
    try:
        return Response(cleaning_service.preview(dataset, data))
    except DataError as exc:
        raise ValidationError({"detail": str(exc)}) from exc


@api_view(["POST"])
def apply_clean(request, dataset_id):
    dataset, data = operation_request(request, dataset_id)
    try:
        output = cleaning_service.apply(dataset, data)
    except DataError as exc:
        raise ValidationError({"detail": str(exc)}) from exc
    dataset.latest_version = output
    return Response(
        {
            **services.metadata(dataset),
            "output_version": str(output.id),
            "version_number": output.number,
        },
        status=201,
    )


@api_view(["GET"])
def download(request, dataset_id):
    dataset = get_object_or_404(dataset_queryset(request), id=dataset_id)
    version = dataset.latest_version
    requested = request.query_params.get("version")
    if requested:
        try:
            version_id = uuid.UUID(requested)
        except ValueError as exc:
            raise ValidationError({"detail": "Invalid version identifier."}) from exc
        version = get_object_or_404(DatasetVersion, dataset=dataset, id=version_id)
    try:
        data, escaped = safe_csv(cleaning_service.source_frame(version))
        if settings.PUBLIC_MODE and len(data) > settings.MAX_DOWNLOAD_BYTES:
            raise DataError(
                "The spreadsheet-safe export exceeds the hosted download limit. Reduce the dataset locally."
            )
    except DataError as exc:
        raise ValidationError({"detail": str(exc)}) from exc
    response = FileResponse(
        BytesIO(data),
        as_attachment=True,
        filename=f"datasleuth-{dataset.id}-v{version.number}.csv",
        content_type="text/csv; charset=utf-8",
    )
    response["X-CSV-Escaped-Cells"] = str(escaped)
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "no-store"
    return response


@api_view(["GET"])
def history(request, dataset_id):
    dataset = get_object_or_404(dataset_queryset(request), id=dataset_id)
    log = operation_log(dataset)
    if request.query_params.get("download") == "1":
        response = JsonResponse(log)
        response["Content-Disposition"] = (
            f'attachment; filename="datasleuth-{dataset.id}-operations.json"'
        )
        response["Cache-Control"] = "no-store"
        return response
    return Response(log)


@api_view(["GET"])
def report(request, dataset_id):
    dataset = get_object_or_404(dataset_queryset(request), id=dataset_id)
    response = JsonResponse(summary_report(dataset))
    response["Content-Disposition"] = (
        f'attachment; filename="datasleuth-{dataset.id}-report.json"'
    )
    response["Cache-Control"] = "no-store"
    return response


@api_view(["GET"])
@authentication_classes([])
@permission_classes([])
def visitor_session(request):
    if request.headers.get("Sec-Fetch-Site") == "cross-site":
        return Response(
            {"detail": "Open DataSleuth directly to start a session."}, status=403
        )
    if settings.PUBLIC_MODE:
        if "visitor" not in request.session:
            request.session["visitor"] = str(uuid.uuid4())
        token = get_token(request)
    else:
        token = None
    return Response(
        {
            "public_mode": settings.PUBLIC_MODE,
            "csrf_token": token,
            "retention_seconds": (
                settings.DATASET_TTL_SECONDS if settings.PUBLIC_MODE else None
            ),
        }
    )


@api_view(["GET"])
@authentication_classes([])
@permission_classes([])
def maintenance(request):
    expected = f"Bearer {settings.CRON_SECRET}"
    if not settings.CRON_SECRET or not secrets.compare_digest(
        request.headers.get("Authorization", ""), expected
    ):
        return Response({"detail": "Not found."}, status=404)
    return Response({"removed_datasets": purge_expired()})
