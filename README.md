# asset-manager-mock-01

## セットアップ

1. 仮想環境を作成し、Djangoをインストールする

```
python -m venv .venv
.venv\Scripts\activate
pip install django
```

2. マイグレーションを実行する

```
python manage.py migrate
```

3. 開発サーバを起動する

```
python manage.py runserver
```

4. 画面にアクセスする

- http://127.0.0.1:8000/assets/graph/