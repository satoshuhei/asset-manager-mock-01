## 2026-02-11 00:00 JST / Task-0004

### Instruction
タスク:資産管理の構成を管理するために、画面操作をイメージするためのモックを作成したいです。 資産はデバイスとライセンスと消耗品の分類でいいですかね。n:n:nの構成を、直感的に参照させて、登録させて、変更させたいです。
jsPlumbを活用した、カード接続（ブロック接続型）で進めてください。

まず、実装方針のみを日本語で提示してください。
次を必ず含めること:
1) 追加/変更するファイル一覧（パス単位）
2) 画面/URL一覧
3) データモデル案（テーブル/関連）
4) Form設計（受け取る項目、検証ポイント）
5) Service設計（関数/メソッド名、責務、トランザクション方針）
6) 例外/エラー表示方針
7) テスト方針（どこをどうテストするか）

まだコードは書かないでください。

### Instruction Summary
資産（デバイス/ライセンス/消耗品）のn:n:n構成を、jsPlumbのカード接続UIで参照・登録・変更できるモックとして実装する。

### Design Interpretation
Django SSR前提でViewは薄く、入力検証はForm/ModelForm、保存や関連更新はservices層に集約する。CDNは禁止のためjsPlumbはstatic/vendorへ同梱する。

### Change Plan
- 追加ファイル:
  - manage.py
  - config/__init__.py
  - config/settings.py
  - config/urls.py
  - config/wsgi.py
  - config/asgi.py
  - assets/__init__.py
  - assets/apps.py
  - assets/models.py
  - assets/forms.py
  - assets/services/__init__.py
  - assets/services/asset_graph_service.py
  - assets/views.py
  - assets/urls.py
  - assets/migrations/__init__.py
  - assets/migrations/0001_initial.py
  - templates/base.html
  - templates/assets/graph.html
  - static/assets/graph.js
  - static/assets/graph.css
  - static/vendor/jsplumb/jsplumb.min.js
  - tests/assets/__init__.py
  - tests/assets/test_services_asset_graph.py
  - tests/assets/test_forms.py
- 変更ファイル:
  - なし
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 画面UI/フォーム/サービス/ルーティング/静的アセットの追加により、n:n:n構成の参照・登録・変更を実現するため

### Implementation Summary
Djangoプロジェクト骨格、資産モデル、関連保存サービス、カード接続UI、静的アセット同梱、テストの最小構成を追加する。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0028

### Instruction
承認します。

### Instruction Summary
スロット型UIの実装に着手する。

### Design Interpretation
Django SSRを維持し、JSON→Form検証→Service保存の流れで構成を保存する。スロット判定はフロントで行い、サーバ側で再検証する。

### Change Plan
- 追加ファイル:
  - static/assets/slot_graph.js
  - static/assets/slot_graph.css
  - templates/assets/slot_graph.html
- 変更ファイル:
  - assets/forms.py
  - assets/services/asset_graph_service.py
  - assets/views.py
  - assets/urls.py
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - スロット型UIの表示と保存フローを追加するため

### Implementation Summary
スロット型UIの画面/JS/CSSと保存フローを追加した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0027

### Instruction
追加で、型の合う合わないの定義を画面上に明記してください。これはデバッグ用の機能です、

### Instruction Summary
型一致/不一致の定義を画面に明記する（デバッグ用）。

### Design Interpretation
UIの説明追加のみで対応し、保存フローやservices層は変更しない。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - templates/assets/bucket_graph.html
  - static/assets/bucket_graph.css
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 型一致の定義を画面上に明示するため

### Implementation Summary
バケットUIに型一致/不一致の定義を追記した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0025

### Instruction
何を入れても、型が合わないため吸着できませんエラーになります。

### Instruction Summary
バケットの型判定が常に失敗する問題を修正する。

### Design Interpretation
UI側の型判定とバケット定義を正規化し、吸着判定が正しく動くようにする。保存フローは維持する。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - static/assets/bucket_graph.js
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 型判定の整合性を回復し、吸着できるようにするため

### Implementation Summary
型の正規化とバケット選択ロジックを見直し、適合バケットのみ吸着判定するように修正した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0024

### Instruction
バケットのサイズを調整してください。
今は下図でして、バケットのサイズが小さいです。

### Instruction Summary
バケットのサイズを拡大して見やすくする。

### Design Interpretation
UIの見た目調整のみを行い、保存フローやservices層は変更しない。必要ならバケット定義の寸法も調整する。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - static/assets/bucket_graph.css
  - assets/services/asset_graph_service.py
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - バケットの視認性を改善するため

### Implementation Summary
バケットの寸法と表示サイズを拡大した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0023

### Instruction
1

### Instruction Summary
バケット＋制約型UIの動作確認を実行する。

### Design Interpretation
コード変更は行わず、サンプルデータ投入と開発サーバ起動で動作確認を行う。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - なし
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 動作確認の実行のみを行うため

### Implementation Summary
サンプルデータ生成と開発サーバ起動を行い、確認手順を案内する。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0022

### Instruction
go

### Instruction Summary
Interact.js前提のバケット＋制約型モックを実装する。

### Design Interpretation
Django SSRを維持し、Form検証→Service保存の流れでJSONを扱う。外部依存は追加せず、静的JSで最小モックを実装する。

### Change Plan
- 追加ファイル:
  - templates/assets/bucket_graph.html
  - static/assets/bucket_graph.css
  - static/assets/bucket_graph.js
- 変更ファイル:
  - templates/base.html
  - assets/forms.py
  - assets/services/asset_graph_service.py
  - assets/views.py
  - assets/urls.py
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - バケットUIと保存フローを追加し、JSON検証とサービス保存を実装するため

### Implementation Summary
バケット型UIの画面/静的JS/CSS、フォーム検証、サービス保存、ルーティングを追加した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0012

### Instruction
動作確認したいです。再起動してください。

### Instruction Summary
開発サーバを再起動して動作確認を行う。

### Design Interpretation
コード変更は行わず、開発サーバの再起動のみを実施する。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - なし
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 動作確認のために開発サーバを再起動するため

### Implementation Summary
開発サーバを停止し、再起動する。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0011

### Instruction
GUIが変です。カードをクリックすると、カードが別の場所にワープします。

### Instruction Summary
カードクリック時のワープ挙動を修正する。

### Design Interpretation
UIのドラッグ処理のみを調整し、クリック時は移動しないようにする。services層や保存処理は変更しない。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - static/assets/graph.js
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - クリック時の誤移動を防止し、ドラッグのみで位置変更するため

### Implementation Summary
ドラッグ開始の閾値と直後クリック抑止を追加し、クリック時の座標更新を防止した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0010

### Instruction
動作確認したいです。準備と手順説明を、実行してください。

### Instruction Summary
動作確認の準備を実行し、確認手順を提示する。

### Design Interpretation
コード変更は行わず、サンプルデータ投入と既存手順に従った確認を行う。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - なし
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 動作確認の準備と手順提示のみを行うため

### Implementation Summary
サンプルデータ生成コマンドを実行し、確認手順を案内する。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0009

### Instruction
サンプルデータを作成する仕組みを作成してください。
ECU開発業務で使いそうな、リアルなサンプルデータでお願いします。

### Instruction Summary
ECU開発業務を想定したリアルなサンプルデータ生成の仕組みを追加する。

### Design Interpretation
生成ロジックはservices層に置き、管理コマンドから実行できるようにする。外部依存は追加しない。

### Change Plan
- 追加ファイル:
  - assets/services/sample_data_service.py
  - assets/management/__init__.py
  - assets/management/commands/__init__.py
  - assets/management/commands/seed_sample_data.py
- 変更ファイル:
  - なし
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - ECU開発向けのサンプルデータを再現可能にするため

### Implementation Summary
ECU開発に即した資産データと関連を生成する管理コマンドを追加する。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0008

### Instruction
動作確認したいです。

### Instruction Summary
マイグレーションと開発サーバ起動で画面動作を確認する。

### Design Interpretation
コード変更は行わず、READMEの手順に従ってDB初期化とサーバ起動を行う。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - なし
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 動作確認のみを実施するため

### Implementation Summary
migrateとrunserverを実行し、/assets/graph/でUIの確認を行う。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0007

### Instruction
2 go

### Instruction Summary
接続の方向性表示（矢印やラベル）を追加する。

### Design Interpretation
UI拡張はstatic/テンプレートの範囲で実施し、保存処理やservices層は変更しない。CDN禁止を維持する。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - static/assets/graph.js
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 接続の方向性を矢印で可視化するため

### Implementation Summary
SVGの接続線に矢印マーカーを追加し、接続方向を表示した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0006

### Instruction
2 go

### Instruction Summary
接続の重複防止と削除の取り消し（Undo）機能を追加する。

### Design Interpretation
UI拡張はstatic/テンプレートの範囲で実施し、保存処理やservices層は変更しない。CDN禁止を維持する。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - templates/assets/graph.html
  - static/assets/graph.js
  - static/assets/graph.css
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - 重複接続防止と削除の取り消し操作を追加するため

### Implementation Summary
重複接続チェックとUndo操作を追加し、UIボタンと状態制御を反映した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK

---

## 2026-02-11 00:00 JST / Task-0005

### Instruction
1と2と3を進めてください。

### Instruction Summary
マイグレーションと動作確認の手順を用意し、UIの操作性（接続削除・フィルタ）を拡張し、コミットまで進める。

### Design Interpretation
手順はREADMEに明記し、UI拡張はstaticとテンプレートの範囲で実施する。保存処理はservices層を維持し、外部CDNは使用しない。

### Change Plan
- 追加ファイル:
  - なし
- 変更ファイル:
  - README.md
  - templates/assets/graph.html
  - static/assets/graph.js
  - static/assets/graph.css
- 削除ファイル:
  - なし
- 各変更理由（1行）
  - マイグレーション手順の提示と、接続削除・フィルタの操作性を追加するため

### Implementation Summary
READMEに実行手順を追加し、カード接続UIにフィルタと接続削除を追加した。

### Self-Check
- services層遵守: OK
- Form検証遵守: OK
- CDN未使用: OK
- 日本語出力: OK
