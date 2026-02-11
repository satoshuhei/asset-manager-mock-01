# 詳細設計書（SPA構成編集）

## 1. 画面詳細
### 1.1 構成編集画面
- URL: /assets/configurations/<id>/edit/
- 画面構成
  - ツールバー（保存ボタン/ステータス）
  - パレット領域（3種）
  - スロット領域（3種）

## 2. API詳細
### 2.1 GET /assets/api/configurations/<id>/edit/
- 入力: <id>
- 出力:
```json
{
  "configuration": {"id": 1, "name": "構成1"},
  "assets": {
    "device": [{"id": 1, "name": "HIL-01"}],
    "license": [{"id": 10, "name": "MATLAB"}],
    "consumable": [{"id": 20, "name": "ESD保護部品"}]
  },
  "slots": [
    {"slot_id": "device_slot", "type": "device_slot", "items": [1]},
    {"slot_id": "license_slot", "type": "license_slot", "items": [10]},
    {"slot_id": "consumable_slot", "type": "consumable_slot", "items": [20]}
  ]
}
```

### 2.2 POST /assets/api/configurations/<id>/save/
- 入力:
```json
{
  "slots": [
    {"slot_id": "device_slot", "type": "device_slot", "items": [1, 2]},
    {"slot_id": "license_slot", "type": "license_slot", "items": [10]},
    {"slot_id": "consumable_slot", "type": "consumable_slot", "items": [20]}
  ]
}
```
- 出力: {"message": "保存しました。"}

## 3. Form詳細
- slots: 配列必須
- slot_id/type: 3種固定、同一値
- items: 整数配列、重複禁止
- 型一致（slot_typeとasset_type）
- ID存在確認
- 権限チェック（change_configuration）

## 4. Service詳細
- load_configuration_edit(configuration_id)
  - Configurationの取得/作成
  - Asset一覧の取得
  - ConfigurationItemからslots配列を生成
- save_configuration_edit(configuration_id, slots)
  - transaction.atomic
  - ConfigurationItemを全削除
  - order_indexを順序として再生成

## 5. React詳細
- State
  - assets, slots, errors, saving
- 操作
  - 追加: パレットからslot.itemsへ追加
  - 削除: slot.itemsから削除
  - 並び替え: ↑↓で配列を入れ替え
- 保存
  - JSON送信
  - エラー表示（日本語）
