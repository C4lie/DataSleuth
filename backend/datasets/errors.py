import logging
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response

logger = logging.getLogger(__name__)


def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is not None:
        return response
    logger.error('Unhandled API error category=%s', type(exc).__name__)
    return Response({'detail': 'Processing failed. Please retry or use a smaller CSV.'}, status=500)
