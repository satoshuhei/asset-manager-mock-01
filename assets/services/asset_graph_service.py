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

BUCKET_DEFINITIONS = [
    ("license", 240, 8, 220, 76),
    ("consumable", 240, 94, 220, 76),
]

SLOT_DEFINITIONS = [
    ("license", 220, 16, 220, 120),
    ("consumable", 220, 152, 220, 120),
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
    def load_slot_graph():
        nodes = []
        slots = []

        for node_type, model in ASSET_MODEL_MAP.items():
            for index, asset in enumerate(model.objects.all().order_by("id")):
                layout = AssetGraphLayout.objects.filter(
                    node_type=node_type, node_id=asset.id
                ).first()
                x = layout.x if layout else 60 + (index * 340)
                y = layout.y if layout else 40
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
                    for slot_type, offset_x, offset_y, width, height in SLOT_DEFINITIONS:
                        slots.append(
                            {
                                "id": f"device-{asset.id}-{slot_type}",
                                "owner_id": asset.id,
                                "accepts": [slot_type],
                                "x": x + offset_x,
                                "y": y + offset_y,
                                "w": width,
                                "h": height,
                            }
                        )

        placements = []
        for relation in AssetRelation.objects.all():
            if relation.from_type != AssetRelation.TYPE_DEVICE:
                continue
            slot_id = f"device-{relation.from_id}-{relation.to_type}"
            placements.append({"slot_id": slot_id, "node_id": relation.to_id})

        return {"nodes": nodes, "slots": slots, "placements": placements}

    @staticmethod
    @transaction.atomic
    def save_slot_graph(nodes, slots, placements):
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

        slot_map = {slot["id"]: slot for slot in slots}
        node_map = {id_map.get(node["id"], node["id"]): node for node in nodes}

        AssetRelation.objects.all().delete()
        for placement in placements:
            slot = slot_map.get(placement["slot_id"])
            node_id = id_map.get(placement["node_id"], placement["node_id"])
            node = node_map.get(node_id)
            if not slot or not node:
                continue
            if node["type"] not in slot["accepts"]:
                continue
            AssetRelation.objects.create(
                from_type=AssetRelation.TYPE_DEVICE,
                from_id=slot["owner_id"],
                to_type=node["type"],
                to_id=node_id,
                relation_type="slot",
            )

    @staticmethod
    def load_bucket_graph():
        nodes = []
        buckets = []

        for node_type, model in ASSET_MODEL_MAP.items():
            for index, asset in enumerate(model.objects.all().order_by("id")):
                layout = AssetGraphLayout.objects.filter(
                    node_type=node_type, node_id=asset.id
                ).first()
                x = layout.x if layout else 60 + (index * 220)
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
                    for bucket_type, offset_x, offset_y, width, height in BUCKET_DEFINITIONS:
                        buckets.append(
                            {
                                "id": f"device-{asset.id}-{bucket_type}",
                                "owner_id": asset.id,
                                "accepts": [bucket_type],
                                "x": x + offset_x,
                                "y": y + offset_y,
                                "w": width,
                                "h": height,
                            }
                        )

        links = []
        for relation in AssetRelation.objects.all():
            if relation.from_type != AssetRelation.TYPE_DEVICE:
                continue
            bucket_id = f"device-{relation.from_id}-{relation.to_type}"
            links.append({"bucket_id": bucket_id, "node_id": relation.to_id})

        return {"nodes": nodes, "buckets": buckets, "links": links}

    @staticmethod
    @transaction.atomic
    def save_bucket_graph(nodes, buckets, links):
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

        bucket_map = {bucket["id"]: bucket for bucket in buckets}
        node_map = {id_map.get(node["id"], node["id"]): node for node in nodes}

        AssetRelation.objects.all().delete()
        for link in links:
            bucket = bucket_map.get(link["bucket_id"])
            node_id = id_map.get(link["node_id"], link["node_id"])
            node = node_map.get(node_id)
            if not bucket or not node:
                continue
            if node["type"] not in bucket["accepts"]:
                continue
            AssetRelation.objects.create(
                from_type=AssetRelation.TYPE_DEVICE,
                from_id=bucket["owner_id"],
                to_type=node["type"],
                to_id=node_id,
                relation_type="bucket",
            )

    @staticmethod
    def load_slot_graph():
        nodes = []
        slots = []

        for node_type, model in ASSET_MODEL_MAP.items():
            for index, asset in enumerate(model.objects.all().order_by("id")):
                layout = AssetGraphLayout.objects.filter(
                    node_type=node_type, node_id=asset.id
                ).first()
                x = layout.x if layout else 60 + (index * 220)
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
                    for slot_type, offset_x, offset_y, width, height in SLOT_DEFINITIONS:
                        slots.append(
                            {
                                "id": f"device-{asset.id}-{slot_type}",
                                "owner_id": asset.id,
                                "accepts": [slot_type],
                                "x": x + offset_x,
                                "y": y + offset_y,
                                "w": width,
                                "h": height,
                            }
                        )

        placements = []
        for relation in AssetRelation.objects.all():
            if relation.from_type != AssetRelation.TYPE_DEVICE:
                continue
            slot_id = f"device-{relation.from_id}-{relation.to_type}"
            placements.append({"slot_id": slot_id, "node_id": relation.to_id})

        return {"nodes": nodes, "slots": slots, "placements": placements}

    @staticmethod
    @transaction.atomic
    def save_slot_graph(nodes, slots, placements):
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

        slot_map = {slot["id"]: slot for slot in slots}
        node_map = {id_map.get(node["id"], node["id"]): node for node in nodes}

        AssetRelation.objects.all().delete()
        for placement in placements:
            slot = slot_map.get(placement["slot_id"])
            node_id = id_map.get(placement["node_id"], placement["node_id"])
            node = node_map.get(node_id)
            if not slot or not node:
                continue
            if node["type"] not in slot["accepts"]:
                continue
            AssetRelation.objects.create(
                from_type=AssetRelation.TYPE_DEVICE,
                from_id=slot["owner_id"],
                to_type=node["type"],
                to_id=node_id,
                relation_type="slot",
            )
