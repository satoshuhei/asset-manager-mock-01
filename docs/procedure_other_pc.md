# 別PCでの動作確認手順（Windows 10/11）

## 1. 前提
- Python 3.12
- Git
- Node.js（npm含む）

## 2. セットアップ
1) リポジトリを取得
```
git clone <REPO_URL>
cd asset-manager-mock-01
```

2) Python仮想環境の作成と有効化
```
python -m venv .venv
.venv\Scripts\activate
```

3) 依存インストール
```
pip install -r requirements.txt
npm install
```

4) マイグレーション
```
python manage.py migrate
```

5) サンプルデータ（必要に応じて）
```
python manage.py seed_sample_data
```

6) SPAビルド
```
npm run build:config-editor
```

## 3. 起動と確認
1) サーバ起動
```
python manage.py runserver
```

2) 画面確認
- http://127.0.0.1:8000/assets/configurations/1/edit/

## 4. 確認ポイント
- パレットが表示される
- 追加/削除/並び替えが動く
- 保存で成功メッセージが出る
- 不正入力時にエラーが日本語で表示される
