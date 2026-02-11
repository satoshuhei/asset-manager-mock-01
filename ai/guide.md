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
- CDN: 使用しない

フロントエンド依存は npm で取得してよいが、配布物は static/vendor 配下へコピーして同梱する。
ブラウザが読み込むのは static 配下の同梱ファイルのみとする。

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

8. コミットメッセージは日本語で書き、概要と詳細の2段落構成にする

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

## Agent Response Rule

生成AIは、すべての実装指示に対して以下の形式で回答する。

### 1. Instruction Summary
ユーザーから受け取った指示内容を日本語で要約する。
解釈に曖昧さがある場合は明示する。

### 2. Design Interpretation
設計文書（ai/guide.md / docs/architecture.md / ADR）と
どのように整合させるかを説明する。

### 3. Change Plan
以下を明示する。
- 追加するファイル一覧
- 変更するファイル一覧
- 変更理由（各1行）

### 4. Implementation
コードを提示する。

### 5. Self-Check
以下を自己確認する。
- services層に業務ロジックがあるか
- Formで入力検証しているか
- Viewが薄いか
- 外部CDNを使用していないか
- 成果物が日本語で書かれているか

この形式に従わない回答は禁止する。

---

## Agent Logging Rule

生成AIは、すべての実装指示に対して、
以下の内容を docs/agent_log.md に追記する形式で出力する。

### 出力フォーマット

## YYYY-MM-DD HH:MM JST / Task-XXXX

### Instruction
ユーザーから受け取った指示内容（原文）

### Instruction Summary
指示内容の要約

### Design Interpretation
設計文書との整合説明

### Change Plan
- 追加ファイル:
- 変更ファイル:
- 削除ファイル:
- 各変更理由（1行）

### Implementation Summary
実装内容の要約

### Self-Check
- services層遵守: OK / NG
- Form検証遵守: OK / NG
- CDN未使用: OK / NG
- 日本語出力: OK / NG

---

生成AIは、上記のログ形式を提示したうえで、
コードを出力する。

ユーザーの許可なしにログ形式を変更してはならない。

---

## Output Rule

生成AIが作成する成果物（コードコメント、設計文書、README、ADR、ログ出力文言、画面表示文言など）は、原則として日本語で記述する。

- 説明文は日本語で書く
- コメントは日本語で書く
- 変数名・関数名は英語でよいが、説明は日本語で行う
- 英語のみの説明は禁止する

---

生成AIは本ガイドに反する提案を行ってはならない。
