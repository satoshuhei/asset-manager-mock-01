from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="AssetConsumable",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="AssetDevice",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="AssetLicense",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="AssetGraphLayout",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("node_type", models.CharField(choices=[("device", "デバイス"), ("license", "ライセンス"), ("consumable", "消耗品")], max_length=20)),
                ("node_id", models.PositiveIntegerField()),
                ("x", models.IntegerField()),
                ("y", models.IntegerField()),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "unique_together": {("node_type", "node_id")},
            },
        ),
        migrations.CreateModel(
            name="AssetRelation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("from_type", models.CharField(choices=[("device", "デバイス"), ("license", "ライセンス"), ("consumable", "消耗品")], max_length=20)),
                ("from_id", models.PositiveIntegerField()),
                ("to_type", models.CharField(choices=[("device", "デバイス"), ("license", "ライセンス"), ("consumable", "消耗品")], max_length=20)),
                ("to_id", models.PositiveIntegerField()),
                ("relation_type", models.CharField(default="related", max_length=30)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.AddIndex(
            model_name="assetrelation",
            index=models.Index(fields=["from_type", "from_id"], name="assets_asse_from_ty_6f6ae5_idx"),
        ),
        migrations.AddIndex(
            model_name="assetrelation",
            index=models.Index(fields=["to_type", "to_id"], name="assets_asse_to_typ_0c26d0_idx"),
        ),
    ]
