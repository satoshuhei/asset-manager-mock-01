from django.db import transaction

from ..models import (
    AssetConsumable,
    AssetDevice,
    AssetGraphLayout,
    AssetLicense,
    AssetRelation,
)


ASSET_MODEL_MAP = {
    AssetRelation.TYPE_DEVICE: AssetDevice,
    AssetRelation.TYPE_LICENSE: AssetLicense,
    AssetRelation.TYPE_CONSUMABLE: AssetConsumable,
}


class AssetGraphService:
    @staticmethod
    def load_graph():
        nodes = []
        for node_type, model in ASSET_MODEL_MAP.items():
            for index, asset in enumerate(model.objects.all().order_by("id")):
                layout = AssetGraphLayout.objects.filter(
                    node_type=node_type, node_id=asset.id
                ).first()
                nodes.append(
                    {
                        "id": asset.id,
                        "type": node_type,
                        "name": asset.name,
                        "x": layout.x if layout else 40 + (index * 220),
                        "y": layout.y if layout else 60,
                    }
                )

        links = [
            {
                "source_type": relation.from_type,
                "source_id": relation.from_id,
                "target_type": relation.to_type,
                "target_id": relation.to_id,
            }
            for relation in AssetRelation.objects.all()
        ]

        return {"nodes": nodes, "links": links}

    @staticmethod
    @transaction.atomic
    def save_graph(nodes, links):
        id_map = {}

        for node in nodes:
            model = ASSET_MODEL_MAP[node["type"]]
            node_id = node.get("id")

            if node_id is None or node_id < 0:
                asset = model.objects.create(name=node["name"])
                id_map[node_id] = asset.id
                node_id = asset.id
            else:
                model.objects.filter(id=node_id).update(name=node["name"])

            AssetGraphLayout.objects.update_or_create(
                node_type=node["type"],
                node_id=node_id,
                defaults={"x": node["x"], "y": node["y"]},
            )

        AssetRelation.objects.all().delete()
        for link in links:
            source_id = id_map.get(link["source_id"], link["source_id"])
            target_id = id_map.get(link["target_id"], link["target_id"])
            AssetRelation.objects.create(
                from_type=link["source_type"],
                from_id=source_id,
                to_type=link["target_type"],
                to_id=target_id,
            )
