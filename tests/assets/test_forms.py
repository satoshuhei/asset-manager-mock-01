from django.test import TestCase

from assets.forms import GraphSaveForm


class GraphSaveFormTest(TestCase):
    def test_invalid_type(self):
        form = GraphSaveForm(
            {
                "nodes": [{"id": 1, "type": "unknown", "name": "A", "x": 10, "y": 10}],
                "links": [],
            }
        )
        self.assertFalse(form.is_valid())

    def test_valid_payload(self):
        form = GraphSaveForm(
            {
                "nodes": [{"id": 1, "type": "device", "name": "端末A", "x": 10, "y": 10}],
                "links": [],
            }
        )
        self.assertTrue(form.is_valid())
