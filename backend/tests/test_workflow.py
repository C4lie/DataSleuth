import hashlib
import json
import uuid
from django.core.files.uploadedfile import SimpleUploadedFile
from datasets.models import Dataset, DatasetVersion, CleaningOperation
from datasets.storage import read_bytes
from tests.test_upload import UploadTests


class WorkflowTests(UploadTests):
    def setUp(self):
        super().setUp()
        self.original = b'n,c\n1,A\n3,B\nNA,B\n3,B\n'
        uploaded = self.client.post('/api/datasets/upload/', {'file': SimpleUploadedFile('x.csv', self.original)}).json()
        self.dataset_id = uploaded['id']
        self.url = f'/api/datasets/{self.dataset_id}/'
        self.source_version = uploaded['source_version']
        self.operation = {'operation': 'fill_numeric_median', 'column': 'n', 'parameters': {}, 'source_version': self.source_version}

    # Parent upload cases assume an empty database and are not workflow cases.
    test_errors_leave_no_records = None
    test_upload_preserves_source_privately = None

    def post(self, endpoint, data):
        return self.client.post(self.url + endpoint, json.dumps(data), content_type='application/json')

    def test_full_preview_confirm_immutable_flow(self):
        self.assertTrue(self.client.get(self.url + 'profile/').json()['columns'])
        self.assertTrue(self.client.get(self.url + 'issues/').json()['findings'])
        self.assertTrue(self.client.get(self.url + 'recommendations/').json()['recommendations'])
        preview = self.post('preview-clean/', self.operation)
        self.assertEqual(preview.status_code, 200, preview.content)
        self.assertEqual(preview.json()['affected_rows'], 1)
        self.assertEqual(DatasetVersion.objects.count(), 1)
        self.assertEqual(self.post('clean/', self.operation).status_code, 400)
        confirmed = {**self.operation, 'preview_token': preview.json()['preview_token'], 'confirmed': True}
        applied = self.post('clean/', confirmed)
        self.assertEqual(applied.status_code, 201, applied.content)
        dataset = Dataset.objects.get(id=self.dataset_id)
        self.assertEqual(dataset.latest_version.profile['columns'][0]['missing_count'], 0)
        self.assertEqual(read_bytes(dataset.versions.get(number=0)), self.original)
        self.assertEqual(dataset.versions.get(number=0).sha256, hashlib.sha256(self.original).hexdigest())
        self.assertEqual(CleaningOperation.objects.get().affected_rows, 1)
        self.assertEqual(self.post('clean/', confirmed).status_code, 409)
        self.assertEqual(self.post('preview-clean/', self.operation).status_code, 409)

    def test_mismatched_tampered_or_unconfirmed_preview_rejected(self):
        preview = self.post('preview-clean/', self.operation).json()
        base = {**self.operation, 'preview_token': preview['preview_token'], 'confirmed': True}
        for changes in [{'confirmed': False}, {'confirmed': 'true'}, {'preview_token': 'tampered'},
                        {'operation': 'fill_mode'}, {'column': 'c'}, {'parameters': {'x': 1}},
                        {'source_version': str(uuid.uuid4())}, {'extra': 'bad'}]:
            with self.subTest(changes=changes):
                self.assertIn(self.post('clean/', {**base, **changes}).status_code, [400, 409])
        self.assertEqual(DatasetVersion.objects.count(), 1)
        self.assertFalse(CleaningOperation.objects.exists())
