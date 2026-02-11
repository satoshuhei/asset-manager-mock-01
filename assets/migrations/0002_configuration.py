from django.db import migrations, models


default_auto_field = "django.db.models.BigAutoField"


class Migration(migrations.Migration):
    dependencies = [
        ("assets", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Configuration",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=200)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="ConfigurationItem",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "slot_type",
                    models.CharField(
                        choices=[
                            ("device_slot", "デバイススロット"),
                            ("license_slot", "ライセンススロット"),
                            ("consumable_slot", "消耗品スロット"),
                        ],
                        max_length=30,
                    ),
                ),
                (
                    "asset_type",
                    models.CharField(
                        choices=[
                            ("device", "デバイス"),
                            ("license", "ライセンス"),
                            ("consumable", "消耗品"),
                        ],
                        max_length=20,
                    ),
                ),
                ("asset_id", models.PositiveIntegerField()),
                ("order_index", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "configuration",
                    models.ForeignKey(
                        on_delete=models.deletion.CASCADE,
                        related_name="items",
                        to="assets.configuration",
                    ),
                ),
            ],
            options={
                "unique_together": {("configuration", "asset_type", "asset_id")},
            },
        ),
        migrations.AddIndex(
            model_name="configurationitem",
            index=models.Index(
                fields=["configuration", "slot_type", "order_index"],
                name="assets_conf_config_7ed2f1_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="configurationitem",
            index=models.Index(
                fields=["asset_type", "asset_id"],
                name="assets_conf_asset_t_9e3b1d_idx",
            ),
        ),
    ]
