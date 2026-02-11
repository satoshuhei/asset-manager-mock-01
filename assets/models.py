from django.db import models


class AssetDevice(models.Model):
    name = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class AssetLicense(models.Model):
    name = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class AssetConsumable(models.Model):
    name = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class AssetRelation(models.Model):
    TYPE_DEVICE = "device"
    TYPE_LICENSE = "license"
    TYPE_CONSUMABLE = "consumable"

    ASSET_TYPES = [
        (TYPE_DEVICE, "デバイス"),
        (TYPE_LICENSE, "ライセンス"),
        (TYPE_CONSUMABLE, "消耗品"),
    ]

    from_type = models.CharField(max_length=20, choices=ASSET_TYPES)
    from_id = models.PositiveIntegerField()
    to_type = models.CharField(max_length=20, choices=ASSET_TYPES)
    to_id = models.PositiveIntegerField()
    relation_type = models.CharField(max_length=30, default="related")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["from_type", "from_id"]),
            models.Index(fields=["to_type", "to_id"]),
        ]


class AssetGraphLayout(models.Model):
    node_type = models.CharField(max_length=20, choices=AssetRelation.ASSET_TYPES)
    node_id = models.PositiveIntegerField()
    x = models.IntegerField()
    y = models.IntegerField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("node_type", "node_id")


class Configuration(models.Model):
    name = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class ConfigurationItem(models.Model):
    SLOT_DEVICE = "device_slot"
    SLOT_LICENSE = "license_slot"
    SLOT_CONSUMABLE = "consumable_slot"

    SLOT_TYPES = [
        (SLOT_DEVICE, "デバイススロット"),
        (SLOT_LICENSE, "ライセンススロット"),
        (SLOT_CONSUMABLE, "消耗品スロット"),
    ]

    configuration = models.ForeignKey(
        Configuration, on_delete=models.CASCADE, related_name="items"
    )
    slot_type = models.CharField(max_length=30, choices=SLOT_TYPES)
    asset_type = models.CharField(max_length=20, choices=AssetRelation.ASSET_TYPES)
    asset_id = models.PositiveIntegerField()
    order_index = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("configuration", "asset_type", "asset_id")
        indexes = [
            models.Index(fields=["configuration", "slot_type", "order_index"]),
            models.Index(fields=["asset_type", "asset_id"]),
        ]
