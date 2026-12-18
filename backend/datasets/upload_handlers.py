from django.core.files.uploadhandler import FileUploadHandler, StopUpload
from django.conf import settings


class BoundedUploadHandler(FileUploadHandler):
    """Enforce the actual streamed file bytes even without Content-Length."""

    def __init__(self, request):
        super().__init__(request)
        self.received = 0

    def receive_data_chunk(self, raw_data, start):
        self.received += len(raw_data)
        if self.received > settings.MAX_UPLOAD_BYTES:
            self.request._datasleuth_upload_exceeded = True
            raise StopUpload(connection_reset=True)
        return raw_data

    def file_complete(self, file_size):
        return None
