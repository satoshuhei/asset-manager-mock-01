from django import forms

from .models import AssetDevice, AssetRelation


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


class BucketGraphSaveForm(forms.Form):
    nodes = forms.JSONField()
    buckets = forms.JSONField()
    links = forms.JSONField()

    BUCKET_ACCEPTS = {"license", "consumable"}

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
            if not isinstance(node_id, int):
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

    def clean_buckets(self):
        buckets = self.cleaned_data["buckets"]
        if not isinstance(buckets, list):
            raise forms.ValidationError("bucketsは配列で指定してください。")

        cleaned = []
        for bucket in buckets:
            if not isinstance(bucket, dict):
                raise forms.ValidationError("bucketsの要素はオブジェクトで指定してください。")

            bucket_id = str(bucket.get("id", "")).strip()
            if not bucket_id:
                raise forms.ValidationError("bucketのidは必須です。")

            owner_id = bucket.get("owner_id")
            if not isinstance(owner_id, int):
                raise forms.ValidationError("bucketのowner_idは整数で指定してください。")
            if not AssetDevice.objects.filter(id=owner_id).exists():
                raise forms.ValidationError("bucketのowner_idが存在しません。")

            accepts = bucket.get("accepts")
            if not isinstance(accepts, list) or not accepts:
                raise forms.ValidationError("bucketのacceptsは配列で指定してください。")
            for accepted in accepts:
                if accepted not in dict(AssetRelation.ASSET_TYPES):
                    raise forms.ValidationError("bucketのacceptsに不正なtypeが含まれます。")
                if accepted not in self.BUCKET_ACCEPTS:
                    raise forms.ValidationError("bucketのacceptsはlicense/consumableのみ許可されます。")

            x = bucket.get("x")
            y = bucket.get("y")
            w = bucket.get("w")
            h = bucket.get("h")
            if not all(isinstance(v, int) for v in [x, y, w, h]):
                raise forms.ValidationError("bucketの座標と寸法は整数で指定してください。")

            cleaned.append({
                "id": bucket_id,
                "owner_id": owner_id,
                "accepts": accepts,
                "x": x,
                "y": y,
                "w": w,
                "h": h,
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

            bucket_id = str(link.get("bucket_id", "")).strip()
            if not bucket_id:
                raise forms.ValidationError("linkのbucket_idは必須です。")

            node_id = link.get("node_id")
            if not isinstance(node_id, int):
                raise forms.ValidationError("linkのnode_idは整数で指定してください。")

            cleaned.append({
                "bucket_id": bucket_id,
                "node_id": node_id,
            })

        return cleaned

    def clean(self):
        cleaned_data = super().clean()
        nodes = cleaned_data.get("nodes", [])
        buckets = cleaned_data.get("buckets", [])
        links = cleaned_data.get("links", [])

        node_map = {node["id"]: node for node in nodes}
        bucket_map = {bucket["id"]: bucket for bucket in buckets}

        for link in links:
            bucket = bucket_map.get(link["bucket_id"])
            node = node_map.get(link["node_id"])
            if not bucket:
                raise forms.ValidationError("linksのbucket_idがbucketsに存在しません。")
            if not node:
                raise forms.ValidationError("linksのnode_idがnodesに存在しません。")
            if node["type"] not in bucket["accepts"]:
                raise forms.ValidationError("bucketのacceptsに合致しないnodeが指定されています。")

        return cleaned_data


class SlotGraphSaveForm(forms.Form):
    nodes = forms.JSONField()
    slots = forms.JSONField()
    placements = forms.JSONField()

    SLOT_ACCEPTS = {"license", "consumable"}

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
            if not isinstance(node_id, int):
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

    def clean_slots(self):
        slots = self.cleaned_data["slots"]
        if not isinstance(slots, list):
            raise forms.ValidationError("slotsは配列で指定してください。")

        cleaned = []
        for slot in slots:
            if not isinstance(slot, dict):
                raise forms.ValidationError("slotsの要素はオブジェクトで指定してください。")

            slot_id = str(slot.get("id", "")).strip()
            if not slot_id:
                raise forms.ValidationError("slotのidは必須です。")

            owner_id = slot.get("owner_id")
            if not isinstance(owner_id, int):
                raise forms.ValidationError("slotのowner_idは整数で指定してください。")
            if not AssetDevice.objects.filter(id=owner_id).exists():
                raise forms.ValidationError("slotのowner_idが存在しません。")

            accepts = slot.get("accepts")
            if not isinstance(accepts, list) or not accepts:
                raise forms.ValidationError("slotのacceptsは配列で指定してください。")
            for accepted in accepts:
                if accepted not in dict(AssetRelation.ASSET_TYPES):
                    raise forms.ValidationError("slotのacceptsに不正なtypeが含まれます。")
                if accepted not in self.SLOT_ACCEPTS:
                    raise forms.ValidationError("slotのacceptsはlicense/consumableのみ許可されます。")

            x = slot.get("x")
            y = slot.get("y")
            w = slot.get("w")
            h = slot.get("h")
            if not all(isinstance(v, int) for v in [x, y, w, h]):
                raise forms.ValidationError("slotの座標と寸法は整数で指定してください。")

            cleaned.append({
                "id": slot_id,
                "owner_id": owner_id,
                "accepts": accepts,
                "x": x,
                "y": y,
                "w": w,
                "h": h,
            })

        return cleaned

    def clean_placements(self):
        placements = self.cleaned_data["placements"]
        if not isinstance(placements, list):
            raise forms.ValidationError("placementsは配列で指定してください。")

        cleaned = []
        for placement in placements:
            if not isinstance(placement, dict):
                raise forms.ValidationError("placementsの要素はオブジェクトで指定してください。")

            slot_id = str(placement.get("slot_id", "")).strip()
            if not slot_id:
                raise forms.ValidationError("placementのslot_idは必須です。")

            node_id = placement.get("node_id")
            if not isinstance(node_id, int):
                raise forms.ValidationError("placementのnode_idは整数で指定してください。")

            cleaned.append({
                "slot_id": slot_id,
                "node_id": node_id,
            })

        return cleaned

    def clean(self):
        cleaned_data = super().clean()
        nodes = cleaned_data.get("nodes", [])
        slots = cleaned_data.get("slots", [])
        placements = cleaned_data.get("placements", [])

        node_map = {node["id"]: node for node in nodes}
        slot_map = {slot["id"]: slot for slot in slots}

        for placement in placements:
            slot = slot_map.get(placement["slot_id"])
            node = node_map.get(placement["node_id"])
            if not slot:
                raise forms.ValidationError("placementsのslot_idがslotsに存在しません。")
            if not node:
                raise forms.ValidationError("placementsのnode_idがnodesに存在しません。")
            if node["type"] not in slot["accepts"]:
                raise forms.ValidationError("slotのacceptsに合致しないnodeが指定されています。")

        return cleaned_data
