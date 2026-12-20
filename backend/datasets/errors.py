import logging

from django.core.exceptions import (
    RequestDataTooBig,
    TooManyFieldsSent,
    TooManyFilesSent,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)


def exception_handler(exc, context):
    if isinstance(exc, (RequestDataTooBig, TooManyFilesSent, TooManyFieldsSent)):
        return Response(
            {
                "detail": "Request limits exceeded. Send one CSV file within the configured size limit."
            },
            status=400,
        )
    response = drf_exception_handler(exc, context)
    if response is not None:
        return response
    logger.error("Unhandled API error category=%s", type(exc).__name__)
    return Response(
        {"detail": "Processing failed. Please retry or use a smaller CSV."}, status=500
    )
