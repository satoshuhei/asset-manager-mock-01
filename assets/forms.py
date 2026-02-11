from django import forms

from .models import (
    AssetConsumable,
    AssetDevice,
    AssetLicense,
    AssetRelation,
    ConfigurationItem,
)

SLOT_TYPE_MAP = {
    ConfigurationItem.SLOT_DEVICE: (AssetRelation.TYPE_DEVICE, AssetDevice),
    ConfigurationItem.SLOT_LICENSE: (AssetRelation.TYPE_LICENSE, AssetLicense),
    ConfigurationItem.SLOT_CONSUMABLE: (AssetRelation.TYPE_CONSUMABLE, AssetConsumable),
}


class GraphSaveForm(forms.Form):
    nodes = forms.JSONField()
    links = forms.JSONField()

    def clean_nodes(self):
        nodes = self.cleaned_data["nodes"]
        if not isinstance(nodes, list):
            raise forms.ValidationError("nodesは配列で指定してください。")

        cleaned = []
        for node in nodes:
            if not isinstance(node, dict):
                raise forms.ValidationError("nodesの要素はオブジェクトで指定してください。")

            node_type = node.get("type")
            if node_type not in dict(AssetRelation.ASSET_TYPES):
                raise forms.ValidationError("nodeのtypeが不正です。")

            name = str(node.get("name", "")).strip()
            if not name:
                raise forms.ValidationError("nodeのnameは必須です。")

            node_id = node.get("id")
            if node_id is not None and not isinstance(node_id, int):
                raise forms.ValidationError("nodeのidは整数で指定してください。")

            x = node.get("x")
            y = node.get("y")
            if not isinstance(x, int) or not isinstance(y, int):
                raise forms.ValidationError("nodeの座標は整数で指定してください。")

            cleaned.append({
                "id": node_id,
                "type": node_type,
                "name": name,
                "x": x,
                "y": y,
            })

        return cleaned

    def clean_links(self):
        links = self.cleaned_data["links"]
        if not isinstance(links, list):
            raise forms.ValidationError("linksは配列で指定してください。")

        cleaned = []
        for link in links:
            if not isinstance(link, dict):
                raise forms.ValidationError("linksの要素はオブジェクトで指定してください。")

            source_type = link.get("source_type")
            target_type = link.get("target_type")
            if source_type not in dict(AssetRelation.ASSET_TYPES):
                raise forms.ValidationError("source_typeが不正です。")
            if target_type not in dict(AssetRelation.ASSET_TYPES):
                raise forms.ValidationError("target_typeが不正です。")

            source_id = link.get("source_id")
            target_id = link.get("target_id")
            if not isinstance(source_id, int) or not isinstance(target_id, int):
                raise forms.ValidationError("source_id/target_idは整数で指定してください。")

            cleaned.append({
                "source_type": source_type,
                "source_id": source_id,
                "target_type": target_type,
                "target_id": target_id,
            })

        return cleaned

    def clean(self):
        cleaned_data = super().clean()
        nodes = cleaned_data.get("nodes", [])
        links = cleaned_data.get("links", [])
        node_keys = {(node["type"], node["id"]) for node in nodes if node["id"] is not None}

        for link in links:
            if (link["source_type"], link["source_id"]) not in node_keys:
                raise forms.ValidationError("linksのsourceがnodesに存在しません。")
            if (link["target_type"], link["target_id"]) not in node_keys:
                raise forms.ValidationError("linksのtargetがnodesに存在しません。")

        return cleaned_data


class ConfigurationSaveForm(forms.Form):
    slots = forms.JSONField()

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_slots(self):
        slots = self.cleaned_data["slots"]
        if not isinstance(slots, list):
            raise forms.ValidationError("slotsは配列で指定してください。")

        cleaned = []
        seen_slot_types = set()
        seen_items = set()
        ids_by_type = {asset_type: set() for asset_type, _ in SLOT_TYPE_MAP.values()}

        for slot in slots:
            if not isinstance(slot, dict):
                raise forms.ValidationError("slotsの要素はオブジェクトで指定してください。")

            slot_id = str(slot.get("slot_id", "")).strip()
            if not slot_id:
                raise forms.ValidationError("slot_idは必須です。")

            slot_type = slot.get("type")
            if slot_type not in SLOT_TYPE_MAP:
                raise forms.ValidationError("slotのtypeが不正です。")
            if slot_id != slot_type:
                raise forms.ValidationError("slot_idとtypeが一致しません。")
            if slot_type in seen_slot_types:
                raise forms.ValidationError("slotのtypeが重複しています。")

            items = slot.get("items", [])
            if not isinstance(items, list):
                raise forms.ValidationError("itemsは配列で指定してください。")

            cleaned_items = []
            for item_id in items:
                if not isinstance(item_id, int):
                    raise forms.ValidationError("itemsの要素は整数で指定してください。")
                if item_id in cleaned_items:
                    raise forms.ValidationError("items内で重複しています。")
                if item_id in seen_items:
                    raise forms.ValidationError("itemsが重複しています。")
                cleaned_items.append(item_id)
                seen_items.add(item_id)

                asset_type, _ = SLOT_TYPE_MAP[slot_type]
                ids_by_type[asset_type].add(item_id)

            cleaned.append({
                "slot_id": slot_id,
                "type": slot_type,
                "items": cleaned_items,
            })
            seen_slot_types.add(slot_type)

        required_slot_types = set(SLOT_TYPE_MAP.keys())
        if seen_slot_types != required_slot_types:
            raise forms.ValidationError("slotsの種別が不足しています。")

        for slot_type, (asset_type, model) in SLOT_TYPE_MAP.items():
            ids = ids_by_type.get(asset_type, set())
            if not ids:
                continue
            existing = set(model.objects.filter(id__in=ids).values_list("id", flat=True))
            missing = ids - existing
            if missing:
                raise forms.ValidationError("slot内のIDが存在しません。")

        return cleaned

    def clean(self):
        cleaned_data = super().clean()
        if self.user is not None and getattr(self.user, "is_authenticated", False):
            if not self.user.has_perm("assets.change_configuration"):
                raise forms.ValidationError("権限がありません。")
        return cleaned_data
