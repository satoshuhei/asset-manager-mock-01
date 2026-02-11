# 基本設計書（SPA構成編集）

## 1. 構成概要
- 画面枠: Django Template
- 画面本体: React（部分SPA）
- 初期データ: JSON scriptタグで注入
- 保存: JSON API（POST）

## 2. 画面構成
- ヘッダー/ツールバー（SSR）
- Reactマウント領域: <div id="config-editor-root"></div>
- ステータス表示: 保存/エラー

## 3. データ設計（概要）
- Configuration: 構成情報
- ConfigurationItem: スロット配置（slot_type, asset_type, asset_id, order_index）

## 4. API設計（概要）
### GET /assets/api/configurations/<id>/edit/
- 目的: 初期表示データ取得
- 応答: configuration, assets, slots

### POST /assets/api/configurations/<id>/save/
- 目的: スロット配置の保存
- 入力: slots配列
- 出力: 成功メッセージ or エラー

## 5. 画面ロジック
- パレットから追加
- スロット内の並び替え
- 削除
- 保存

## 6. バリデーション方針
- FormでJSON構造・型・重複・存在・権限を検証
- Serviceで保存のみを担当

## 7. ビルド運用
- Reactソース: static/src/config_editor
- バンドル出力: static/vendor/config_editor/app.js
- ビルドコマンド: npm run build:config-editor
