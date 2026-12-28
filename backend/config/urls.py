from django.conf import settings
from django.urls import path
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.response import Response

from datasets import views


@api_view(["GET"])
@authentication_classes([])
@permission_classes([])
def health(request):
    return Response(
        {
            "status": "ok",
            "service": "DataSleuth",
            "limits": {
                "max_upload_bytes": settings.MAX_UPLOAD_BYTES,
                "max_rows": settings.MAX_ROWS,
                "max_columns": settings.MAX_COLUMNS,
                "max_cells": settings.MAX_CELLS,
            },
        }
    )


urlpatterns = [
    path("api/health/", health),
    path("api/session/", views.visitor_session),
    path("api/maintenance/", views.maintenance),
    path("api/datasets/", views.dataset_list),
    path("api/datasets/upload/", views.upload),
    path("api/datasets/<uuid:dataset_id>/profile/", views.profile),
    path("api/datasets/<uuid:dataset_id>/issues/", views.issues),
    path("api/datasets/<uuid:dataset_id>/recommendations/", views.recommendations),
    path("api/datasets/<uuid:dataset_id>/preview-clean/", views.preview_clean),
    path("api/datasets/<uuid:dataset_id>/clean/", views.apply_clean),
    path("api/datasets/<uuid:dataset_id>/download/", views.download),
    path("api/datasets/<uuid:dataset_id>/history/", views.history),
    path("api/datasets/<uuid:dataset_id>/report/", views.report),
]
