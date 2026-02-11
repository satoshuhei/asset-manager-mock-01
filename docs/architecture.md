# Architecture – asset-manager-mock-01

## 1. システム概要

社内向け資産管理モックシステム。  
Djangoを用いたサーバーサイドレンダリング型Webアプリ。

構成：

Browser
  ↓
IIS (Reverse Proxy / HTTPS終端)
  ↓
Waitress (WSGI)
  ↓
Django
  ↓
SQLite

---

## 2. アプリケーション構造

- views: 入出力制御のみ
- forms: 入力バリデーション
- models: データ構造・最小限のドメイン表現
- services（必要時）: 業務ロジック

Viewに業務ロジックを集中させない。

---

## 3. 認証・認可

- 認証方式は別途定義（将来Entra ID SAML想定）
- Django標準の認証機構を基盤とする
- 画面単位で認可制御を行う

---

## 4. データベース方針

- Django ORMを使用する
- 生SQLは原則使用しない
- Migrationでスキーマ管理を行う
- ステータスは列で明示管理する

---

## 5. 非同期・並列方針

- Web層は同期モデル（Waitress）
- 重い処理は将来バックグラウンド化する
- WebSocketは使用しない

---

## 6. ログ・例外

- Python loggingを使用
- 例外は握り潰さない
- 監査ログが必要な操作は明示記録する
