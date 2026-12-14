# ハッカソン開発プロジェクト

## 1. 技術スタック

| 分類 | 使用技術 |
|---|---|
| フロントエンド | React, TypeScript, Vite |
| 3D描画 | Three.js |
| バックエンド | Python 3.12, FastAPI, Uvicorn |
| 機械学習 | PyTorch（CPU版）, Torchvision |
| 画像処理 | OpenCV, NumPy |
| データベース | PostgreSQL 17 |
| 通信 | REST API, WebSocket |
| 開発環境 | Docker, Docker Compose |
| バージョン管理 | Git, GitHub |

## 2. 必要な開発環境

- Windows 11
- Git
- Docker Desktop
- WSL 2
- Visual Studio Code

Node.jsおよびPythonはDockerコンテナ内で動作するため，ホストPCへのインストールは必須ではない．

## 3. 環境構築

Docker Desktopを起動し，プロジェクトのルートディレクトリで以下のコマンドを実行する．

```cmd
copy .env.example .env
```

.env内のPOSTGRES_PASSWORDを任意のパスワードに変更する．既に.envが存在する場合は上書きしないこと．

```cmd
docker compose up --build -d
```

起動状態を確認する．

```cmd
docker compose ps
```

## 4. アクセス先

| サービス | 接続先 |
|---|---|
| フロントエンド | localhost:5173 |
| バックエンド | localhost:8000 |
| APIドキュメント | localhost:8000/docs |
| PostgreSQL | localhost:5432 |

バックエンドコンテナからPostgreSQLに接続する場合，ホスト名にはdbを使用する．

## 5. ディレクトリ構成

```text
.
├── frontend/
│   ├── src/
│   ├── public/
│   ├── Dockerfile
│   ├── package.json
│   └── package-lock.json
├── backend/
│   ├── main.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements.lock.txt
├── compose.yaml
├── .env.example
├── .gitignore
└── README.md
```

## 6. Docker操作コマンド

| コマンド | 用途 |
|---|---|
| docker compose up -d | 環境の起動 |
| docker compose up --build -d | 再構築・起動 |
| docker compose down | 環境の停止 |
| docker compose ps | 起動状態の確認 |
| docker compose logs | ログの確認 |
| docker compose logs -f frontend | フロントエンドのログ監視 |
| docker compose logs -f backend | バックエンドのログ監視 |
| docker compose restart backend | バックエンドの再起動 |

docker compose down -vはデータベースの保存データも削除するため，原則として使用しない．

## 7. Git運用ルール

- mainブランチへの直接pushは原則禁止とする．
- 作業内容に応じてブランチを作成する．
- 作業完了後はPull Requestを作成する．
- マージ前にもう一人の担当者が変更内容を確認する．
- .envなどの機密情報をコミットしない．
- 作業開始前に最新の変更を確認する．
- 共通設定ファイルを変更する場合は事前に共有する．

## 8. 担当範囲

### フロントエンド担当

- React
- TypeScript
- Three.js
- UI・UX

### バックエンド担当

- FastAPI
- PyTorch
- OpenCV
- PostgreSQL

### 共同管理

- compose.yaml
- .env.example
- .gitignore
- README.md
- API仕様

## 9. トラブルシューティング

### Docker Engineに接続できない場合

Docker Desktopが起動していることを確認する．

```cmd
docker info
```

解決しない場合はDocker Desktopを終了し，以下のコマンドを実行してから再起動する．

```cmd
wsl --shutdown
```

実行中のWSL上の作業も停止するため注意すること．

## 10. 事前準備の範囲

ハッカソン開始前は開発環境の構築および汎用的な動作確認のみを行う．作品固有の機能の設計・実装はハッカソン開始後に行う．運営の規定がある場合はそれに従う．