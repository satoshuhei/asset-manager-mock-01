# AI Guide – asset-manager-mock-01

## Why

本プロジェクトは、社内向け業務システムの検証用モックである。  
長期運用・保守性・説明可能性を最優先とする。

生成AIは、速度や流行ではなく、  
可読性・一貫性・変更容易性を優先する。

---

## What

本プロジェクトの前提は以下とする。

- Language: Python
- Framework: Django
- DB: SQLite
- Frontend: Django Template（サーバーサイドレンダリング）
- Hosting: Windows Server + IIS（Reverse Proxy）+ Waitress

生成AIは以下を変更してはならない。

- 技術スタック
- ディレクトリ構造
- アーキテクチャ方針
- 認証方式
- 依存ライブラリの追加

---

## How

生成AIは以下に従ってコードおよび成果物を生成する。

1. Django標準構成を尊重する
2. Viewに業務ロジックを書かない
3. 入力検証は Form / ModelForm、保存は Service 経由で行う
4. 状態管理はDBで行う
5. マジックナンバーを使用しない
6. 曖昧な要件は質問する
7. 業務ロジックは必ず services 層に実装する

### Services 層に関する禁止事項

- View に業務ロジックを書かない
- Model に業務フローを書かない
- signals を使用しない
- Form.save() を直接呼ばない
- 複数モデル更新や状態遷移は必ず Service 経由で行う



### UIに関する補足

UIはカード/バケット/ブロック等のリッチ操作を許可する。

ただし、以下を必ず守る。

- 保存対象の入力データは Django Form / ModelForm で検証する
- JavaScriptで組み立てたデータ（JSONやID配列）も Form を通して検証する
- サーバ側で検証しない入力は保存しない

---

## Output Rule

生成AIが作成する成果物（コードコメント、設計文書、README、ADR、ログ出力文言、画面表示文言など）は、原則として日本語で記述する。

- 説明文は日本語で書く
- コメントは日本語で書く
- 変数名・関数名は英語でよいが、説明は日本語で行う
- 英語のみの説明は禁止する

---

生成AIは本ガイドに反する提案を行ってはならない。
