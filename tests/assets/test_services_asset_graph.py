from django.test import TestCase

from assets.models import AssetRelation
from assets.services.asset_graph_service import AssetGraphService


class AssetGraphServiceTest(TestCase):
    def test_save_graph_creates_relations(self):
        nodes = [
            {"id": -1, "type": "device", "name": "端末A", "x": 10, "y": 10},
            {"id": -2, "type": "license", "name": "ライセンスB", "x": 200, "y": 10},
        ]
        links = [
            {
                "source_type": "device",
                "source_id": -1,
                "target_type": "license",
                "target_id": -2,
            }
        ]

        AssetGraphService.save_graph(nodes=nodes, links=links)

        self.assertEqual(AssetRelation.objects.count(), 1)
