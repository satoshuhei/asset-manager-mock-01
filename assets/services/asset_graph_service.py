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

LEGO_SLOT_DEFINITIONS = [
    ("license", 196, 14),
    ("consumable", 196, 32),
]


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

    @staticmethod
    def load_lego_graph():
        nodes = []
        slot_list = []
        device_layouts = {}

        for node_type, model in ASSET_MODEL_MAP.items():
            for index, asset in enumerate(model.objects.all().order_by("id")):
                layout = AssetGraphLayout.objects.filter(
                    node_type=node_type, node_id=asset.id
                ).first()
                x = layout.x if layout else 60 + (index * 200)
                y = layout.y if layout else 80
                nodes.append(
                    {
                        "id": asset.id,
                        "type": node_type,
                        "name": asset.name,
                        "x": x,
                        "y": y,
                    }
                )
                if node_type == AssetRelation.TYPE_DEVICE:
                    device_layouts[asset.id] = (x, y)

        for device_id, (base_x, base_y) in device_layouts.items():
            for slot_type, offset_x, offset_y in LEGO_SLOT_DEFINITIONS:
                slot_list.append(
                    {
                        "id": f"device-{device_id}-{slot_type}",
                        "owner_type": AssetRelation.TYPE_DEVICE,
                        "owner_id": device_id,
                        "accepts": [slot_type],
                        "x": base_x + offset_x,
                        "y": base_y + offset_y,
                    }
                )

        links = []
        for relation in AssetRelation.objects.all():
            if relation.from_type != AssetRelation.TYPE_DEVICE:
                continue
            slot_id = f"device-{relation.from_id}-{relation.to_type}"
            links.append({"slot_id": slot_id, "node_id": relation.to_id})

        return {"nodes": nodes, "slots": slot_list, "links": links}

    @staticmethod
    @transaction.atomic
    def save_lego_graph(nodes, slots, links):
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

        expected_slots = {}
        device_ids = [
            node["id"] for node in nodes if node["type"] == AssetRelation.TYPE_DEVICE
        ]
        for device_id in device_ids:
            for slot_type, _, _ in LEGO_SLOT_DEFINITIONS:
                slot_id = f"device-{device_id}-{slot_type}"
                expected_slots[slot_id] = {
                    "owner_type": AssetRelation.TYPE_DEVICE,
                    "owner_id": device_id,
                    "accepts": [slot_type],
                }

        AssetRelation.objects.all().delete()
        for link in links:
            slot_id = link["slot_id"]
            node_id = id_map.get(link["node_id"], link["node_id"])
            node = next(
                (item for item in nodes if id_map.get(item["id"], item["id"]) == node_id),
                None,
            )
            slot_def = expected_slots.get(slot_id)
            if not node or not slot_def:
                continue
            if node["type"] not in slot_def["accepts"]:
                continue
            AssetRelation.objects.create(
                from_type=slot_def["owner_type"],
                from_id=slot_def["owner_id"],
                to_type=node["type"],
                to_id=node_id,
                relation_type="lego",
            )
