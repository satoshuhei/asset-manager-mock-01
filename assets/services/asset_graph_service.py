from django.db import transaction

from ..models import (
    AssetConsumable,
    AssetDevice,
    AssetGraphLayout,
    AssetLicense,
    AssetRelation,
    Configuration,
    ConfigurationItem,
)


ASSET_MODEL_MAP = {
    AssetRelation.TYPE_DEVICE: AssetDevice,
    AssetRelation.TYPE_LICENSE: AssetLicense,
    AssetRelation.TYPE_CONSUMABLE: AssetConsumable,
}

SLOT_ASSET_MAP = {
    ConfigurationItem.SLOT_DEVICE: AssetRelation.TYPE_DEVICE,
    ConfigurationItem.SLOT_LICENSE: AssetRelation.TYPE_LICENSE,
    ConfigurationItem.SLOT_CONSUMABLE: AssetRelation.TYPE_CONSUMABLE,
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

    @staticmethod
    def load_configuration_edit(configuration_id):
        configuration, _ = Configuration.objects.get_or_create(
            id=configuration_id, defaults={"name": f"構成{configuration_id}"}
        )

        assets = {
            AssetRelation.TYPE_DEVICE: list(
                AssetDevice.objects.all().order_by("id").values("id", "name")
            ),
            AssetRelation.TYPE_LICENSE: list(
                AssetLicense.objects.all().order_by("id").values("id", "name")
            ),
            AssetRelation.TYPE_CONSUMABLE: list(
                AssetConsumable.objects.all().order_by("id").values("id", "name")
            ),
        }

        slot_items = {slot_type: [] for slot_type in SLOT_ASSET_MAP.keys()}
        for item in ConfigurationItem.objects.filter(
            configuration=configuration
        ).order_by("slot_type", "order_index"):
            slot_items[item.slot_type].append(item.asset_id)

        slots = [
            {
                "slot_id": slot_type,
                "type": slot_type,
                "items": slot_items.get(slot_type, []),
            }
            for slot_type in SLOT_ASSET_MAP.keys()
        ]

        return {
            "configuration": {"id": configuration.id, "name": configuration.name},
            "assets": assets,
            "slots": slots,
        }

    @staticmethod
    @transaction.atomic
    def save_configuration_edit(configuration_id, slots):
        configuration, _ = Configuration.objects.get_or_create(
            id=configuration_id, defaults={"name": f"構成{configuration_id}"}
        )

        ConfigurationItem.objects.filter(configuration=configuration).delete()

        items = []
        for slot in slots:
            slot_type = slot["type"]
            asset_type = SLOT_ASSET_MAP[slot_type]
            for index, asset_id in enumerate(slot["items"]):
                items.append(
                    ConfigurationItem(
                        configuration=configuration,
                        slot_type=slot_type,
                        asset_type=asset_type,
                        asset_id=asset_id,
                        order_index=index,
                    )
                )

        ConfigurationItem.objects.bulk_create(items)
