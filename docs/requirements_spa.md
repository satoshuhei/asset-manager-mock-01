# 要件定義書（SPA構成編集）

## 1. 目的
構成編集画面のみをReactで部分SPA化し、操作性を改善する。その他画面はDjango Template（SSR）を継続利用する。

## 2. 対象範囲
- 対象画面: 構成編集（/configurations/<id>/edit/）
- 対象API: 構成編集の初期データ取得・保存
- 対象データ: 構成（Configuration）とスロット配置（ConfigurationItem）

## 3. 前提・制約
- Django SSRは画面枠のみ、Reactは指定要素にマウントする
- 保存はJSON APIで行い、Formで検証、Serviceで保存する
- 業務ロジックはservices層に集約する
- CDN禁止、ビルド成果物はstatic/vendor配下
- 依存追加はReact導入に必要な最小限のみ
- 出力文言・エラー表示は日本語

## 4. 機能要件
### 4.1 画面
- パレット（デバイス/ライセンス/消耗品）表示
- スロット（device_slot / license_slot / consumable_slot）表示
- パレットからスロットへの追加
- スロット内の削除・並び替え
- 保存ボタンでAPIに送信
- エラーメッセージの日本語表示

### 4.2 データ
- スロット内は複数資産を許可
- スロット内順序は保持
- 位置座標は保存しない
- 型が一致しない追加は禁止

## 5. 非機能要件
- ブラウザ: Windows 10/11 + Edge/Chrome
- 既存SSRのスタイルと共存可能な最小限のCSS
- API応答はJSON、失敗時は日本語メッセージ

## 6. 画面/URL
- 画面: /assets/configurations/<id>/edit/
- API（GET）: /assets/api/configurations/<id>/edit/
- API（POST）: /assets/api/configurations/<id>/save/

## 7. 受け入れ条件
- 画面が表示され、パレット/スロットが描画される
- 追加/削除/並び替えが動作する
- 保存後にAPIが200を返す
- 不正入力時に日本語エラーが表示される
