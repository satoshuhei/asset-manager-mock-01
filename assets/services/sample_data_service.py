from django.db import transaction

from ..models import (
    AssetConsumable,
    AssetDevice,
    AssetGraphLayout,
    AssetLicense,
    AssetRelation,
)


def _create_layout(node_type, node_id, x, y):
    AssetGraphLayout.objects.update_or_create(
        node_type=node_type,
        node_id=node_id,
        defaults={"x": x, "y": y},
    )


def _link(from_type, from_id, to_type, to_id, relation_type="related"):
    AssetRelation.objects.create(
        from_type=from_type,
        from_id=from_id,
        to_type=to_type,
        to_id=to_id,
        relation_type=relation_type,
    )


class SampleDataService:
    @staticmethod
    @transaction.atomic
    def reset_and_seed():
        AssetRelation.objects.all().delete()
        AssetGraphLayout.objects.all().delete()
        AssetDevice.objects.all().delete()
        AssetLicense.objects.all().delete()
        AssetConsumable.objects.all().delete()

        devices = [
            AssetDevice.objects.create(name="ECU-ENG-01 (エンジン制御ECU)", notes="車載ECU / パワートレイン"),
            AssetDevice.objects.create(name="ECU-BCM-02 (ボディ統合ECU)", notes="車載ECU / ボディ制御"),
            AssetDevice.objects.create(name="ECU-ADAS-03 (先進運転支援ECU)", notes="車載ECU / ADAS"),
            AssetDevice.objects.create(name="HIL-RACK-A (HIL試験リグ)", notes="HIL / 検証設備"),
            AssetDevice.objects.create(name="CAN-LOGGER-07 (CANログ取得器)", notes="計測 / ロガー"),
        ]

        licenses = [
            AssetLicense.objects.create(name="AUTOSAR Classic BSW", notes="BSW / ランタイム"),
            AssetLicense.objects.create(name="CANoe Pro", notes="通信 / 検証ツール"),
            AssetLicense.objects.create(name="MISRA C Checker", notes="静的解析 / コーディング規約"),
            AssetLicense.objects.create(name="CompuCal XCP Stack", notes="キャリブレーション"),
            AssetLicense.objects.create(name="Diag UDS Stack", notes="診断 / UDS"),
        ]

        consumables = [
            AssetConsumable.objects.create(name="試作ハーネス 2m", notes="試作 / ハーネス"),
            AssetConsumable.objects.create(name="コネクタ 120pin", notes="試作 / コネクタ"),
            AssetConsumable.objects.create(name="電源ラインフィルタ", notes="試作 / EMC"),
            AssetConsumable.objects.create(name="CAN終端抵抗 120ohm", notes="試作 / 部品"),
            AssetConsumable.objects.create(name="ESD保護部品", notes="試作 / ESD"),
        ]

        base_x = 60
        gap_x = 240
        for index, device in enumerate(devices):
            _create_layout("device", device.id, base_x, 80 + (index * 90))
        for index, license_item in enumerate(licenses):
            _create_layout("license", license_item.id, base_x + gap_x, 80 + (index * 90))
        for index, consumable in enumerate(consumables):
            _create_layout("consumable", consumable.id, base_x + (gap_x * 2), 80 + (index * 90))

        # ECUとライセンスの関係
        _link("device", devices[0].id, "license", licenses[0].id, "bsw")
        _link("device", devices[0].id, "license", licenses[3].id, "calibration")
        _link("device", devices[0].id, "license", licenses[4].id, "diagnostic")
        _link("device", devices[1].id, "license", licenses[0].id, "bsw")
        _link("device", devices[1].id, "license", licenses[4].id, "diagnostic")
        _link("device", devices[2].id, "license", licenses[0].id, "bsw")
        _link("device", devices[2].id, "license", licenses[1].id, "verification")
        _link("device", devices[2].id, "license", licenses[2].id, "quality")

        # ECUと消耗品の関係
        _link("device", devices[0].id, "consumable", consumables[0].id, "prototype")
        _link("device", devices[0].id, "consumable", consumables[3].id, "hardware")
        _link("device", devices[1].id, "consumable", consumables[1].id, "prototype")
        _link("device", devices[2].id, "consumable", consumables[2].id, "emc")
        _link("device", devices[2].id, "consumable", consumables[4].id, "esd")

        # 検証機材の関係
        _link("device", devices[3].id, "license", licenses[1].id, "verification")
        _link("device", devices[3].id, "consumable", consumables[0].id, "harness")
        _link("device", devices[4].id, "license", licenses[1].id, "measurement")
        _link("device", devices[4].id, "consumable", consumables[3].id, "measurement")
