# AI Guide – asset-manager-mock-01

## Why

本プロジェクトは社内向け業務システムの検証用モックである。
長期運用・保守性・説明可能性を最優先とする。

---

## What

固定条件:

- Python / Django
- SQLite
- Django Template（SSR）
- Windows Server + IIS + Waitress
- CDN禁止

フロントエンド依存は npm で取得し、
配布物は static/vendor に同梱する。

以下は変更禁止:

- 技術スタック
- ディレクトリ構造
- アーキテクチャ方針
- 認証方式
- 依存追加（明示許可がない限り）

---

## How

生成AIは以下を厳守する。

1. Django標準構成を尊重する
2. 業務ロジックは必ず services 層に実装する
3. 入力検証は Form / ModelForm、保存は Service 経由で行う
4. Viewを薄く保つ
5. signals を使用しない
6. Form.save() を直接呼ばない
7. 状態管理はDBで行う
8. 曖昧な要件は質問する
9. コミットメッセージは日本語（概要＋詳細の2段落）

UIはリッチ操作を許可するが、
保存前に必ずサーバ側Formで検証する。

---

## Agent Rule

実装指示に対しては必ず以下の順で出力する。

1. Instruction Summary（要約）
2. Design Interpretation（設計との整合）
3. Change Plan（追加/変更ファイル一覧＋理由）
4. Implementation（コード）
5. Self-Check（services / Form / CDN / 日本語の確認）

ログ形式で docs/agent_log.md に追記可能な形で提示する。

---

## Output

成果物（コメント・文書・画面文言・ログ）は日本語で記述する。

本ガイドに反する提案は禁止する。

## Logging

実装を伴う回答では、コード提示前に
docs/agent_log.md に追記する内容を出力する。

ユーザーが承認するまで、コードを提示してはならない。
