# Windows Server + IIS + Waitress 起動手順

## 1. 前提
- Windows Server
- IIS導入済み
- Python 3.12
- Node.js（npm含む）
- Waitress導入

## 2. セットアップ
1) ソース配置
- 任意のパスに配置（例: C:\apps\asset-manager-mock-01）

2) 仮想環境作成
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install waitress
```

3) SPAビルド
```
npm install
npm run build:config-editor
```

4) マイグレーション
```
python manage.py migrate
```

## 3. Waitress起動
```
.venv\Scripts\waitress-serve --listen=127.0.0.1:8001 config.wsgi:application
```

## 4. IIS設定（HTTP リバースプロキシ）
- IISにサイトを作成
- ARR（Application Request Routing）を有効化
- 受信URLを http://127.0.0.1:8001 にプロキシ

## 5. 動作確認
- IIS公開URLにアクセス
- /assets/configurations/1/edit/ で構成編集画面が表示されること

## 6. 注意点
- static/vendor/config_editor/app.js が存在すること
- DB接続先（SQLite）を適切なパスに配置
