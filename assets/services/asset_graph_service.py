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

SLOT_TYPE_MAP = {
    "device_slot": AssetRelation.TYPE_DEVICE,
    "license_slot": AssetRelation.TYPE_LICENSE,
    "consumable_slot": AssetRelation.TYPE_CONSUMABLE,
}

SLOT_LAYOUT = [
    ("device_slot", 680, 60, 220, 160),
    ("license_slot", 680, 240, 220, 160),
    ("consumable_slot", 680, 420, 220, 160),
]

BLOCK_COLUMNS = {
    AssetRelation.TYPE_DEVICE: 40,
    AssetRelation.TYPE_LICENSE: 260,
    AssetRelation.TYPE_CONSUMABLE: 480,
}

BLOCK_START_Y = 80
BLOCK_GAP_Y = 56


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
    def load_slot_magnet():
        nodes = []
        for node_type in [
            AssetRelation.TYPE_DEVICE,
            AssetRelation.TYPE_LICENSE,
            AssetRelation.TYPE_CONSUMABLE,
        ]:
            model = ASSET_MODEL_MAP[node_type]
            for index, asset in enumerate(model.objects.all().order_by("id")):
                if node_type == AssetRelation.TYPE_DEVICE:
                    attrs = [
                        f"DEV-{asset.id:03d}",
                        "ECU評価機",
                        "本社ラボ",
                        "担当: 未割当",
                        "状態: 稼働中",
                    ]
                elif node_type == AssetRelation.TYPE_LICENSE:
                    attrs = [
                        "DSP解析",
                        "年額",
                        "更新: 2026-12",
                    ]
                else:
                    attrs = [
                        "在庫: 12",
                        "保管: 倉庫A",
                    ]
                nodes.append(
                    {
                        "id": asset.id,
                        "type": node_type,
                        "name": asset.name,
                        "attrs": attrs,
                        "x": BLOCK_COLUMNS[node_type],
                        "y": BLOCK_START_Y + (index * BLOCK_GAP_Y),
                    }
                )

        slots = []
        slot_items = {slot_type: [] for slot_type in SLOT_TYPE_MAP.keys()}
        slot_relations = (
            AssetRelation.objects.filter(
                from_id=0, relation_type__in=SLOT_TYPE_MAP.keys()
            )
            .order_by("created_at", "id")
        )
        for relation in slot_relations:
            slot_type = relation.relation_type
            expected_type = SLOT_TYPE_MAP.get(slot_type)
            if relation.from_type != expected_type or relation.to_type != expected_type:
                continue
            slot_items[slot_type].append(relation.to_id)

        for slot_type, x, y, width, height in SLOT_LAYOUT:
            slots.append(
                {
                    "id": slot_type,
                    "type": slot_type,
                    "accepts": [SLOT_TYPE_MAP[slot_type]],
                    "x": x,
                    "y": y,
                    "w": width,
                    "h": height,
                    "items": slot_items.get(slot_type, []),
                }
            )

        return {"nodes": nodes, "slots": slots}

    @staticmethod
    @transaction.atomic
    def save_slot_magnet(slots):
        slot_types = list(SLOT_TYPE_MAP.keys())
        AssetRelation.objects.filter(from_id=0, relation_type__in=slot_types).delete()

        for slot in slots:
            slot_type = slot["type"]
            asset_type = SLOT_TYPE_MAP[slot_type]
            for item_id in slot["items"]:
                AssetRelation.objects.create(
                    from_type=asset_type,
                    from_id=0,
                    to_type=asset_type,
                    to_id=item_id,
                    relation_type=slot_type,
                )
