# AI美術館

描いた絵をAIが判定し、ジャンルごとの「部屋」に分けて展示するWebアプリです。

ブラウザのキャンバスに絵を描いて送信すると、画像認識モデルCLIPが「何の絵か」を判定します。判定結果に応じて、作品は「猫の部屋」「キツネの部屋」のようなラベルごとの部屋に自動で飾られます。確信度が低い場合は「わからない部屋」に入ります。

ハッカソン「ティラノカップ」（テーマ：みせもの）で、2人チームにより開発しました。

## 主な機能

### 描く

- キャンバスへの描画（ペン・消しゴム・塗りつぶし）
- 色パレットとカラーピッカーによる自由な色選択
- 筆の太さ変更、undo、全消去
- 作品タイトルの入力
- 長押しメニュー・テキスト選択・ドラッグを無効化し、タブレットでも描きやすく調整

### AI判定

判定には2つの方式を併用しています。

1. **ゼロショット分類**
   CLIP（ViT-L-14）で絵をベクトル化し、約245種類のラベル文（"a drawing of a cat" など）のベクトルとの近さをsoftmaxで確率に変換して判定します。描かれた部分だけを切り取り、白い正方形にパディングしてからモデルに渡すことで、キャンバス内の位置や大きさの影響を減らしています。

2. **QuickDrawで学習した分類器**
   GoogleのQuick, Draw!データセットの手描き絵をCLIPでベクトル化し、その上にロジスティック回帰分類器を学習させました（線形プロービング）。手描き特有の崩れに強くなります。

学習済み分類器の確信度が0.60以上のときだけ学習側の結果を採用し、それ以外はゼロショット分類にフォールバックします。これにより、対応ラベルの広さと手描きへの強さを両立しています。最終結果の確信度が0.35未満の場合は「わからない部屋」に入ります。

判定結果は、飾られた部屋・top3の候補と確率・送信した作品のサムネイルとして画面に表示されます。

### 展示

- **3D美術館**（`/gallary`）：Three.jsで構築した美術館の中を歩いて作品を見て回れます。AIの判定結果も展示に反映されます。
- **部屋一覧**（`/rooms`）：これまでに描かれた作品をラベルごとに一覧表示します。ジャバラ（アコーディオン）形式で部屋を開閉でき、全部開く／全部閉じるにも対応しています。
- **トップページ**（`/`）：「絵を描く」「美術館に入る」「部屋一覧を見る」への入口をカード形式で表示します。

作品はPostgreSQLに保存され、再起動後も残ります。

## 技術構成

| 分類 | 使用技術 |
|---|---|
| フロントエンド | React / TypeScript / Vite |
| 3D描画 | Three.js |
| バックエンド | Python 3.12 / FastAPI / Uvicorn |
| 機械学習 | PyTorch（CPU版）/ open_clip（ViT-L-14, laion2b_s32b_b82k）/ scikit-learn |
| データベース | PostgreSQL 17 |
| 開発環境 | Docker / Docker Compose |
| バージョン管理 | Git / GitHub |

## セットアップ

必要なもの：Git、Docker Desktop（Windowsの場合はWSL 2）。Node.jsとPythonはコンテナ内で動くため、ホストへのインストールは必須ではありません。

```cmd
copy .env.example .env
```

`.env` 内の `POSTGRES_PASSWORD` を任意のパスワードに変更してください。既に `.env` が存在する場合は上書きしないでください。

```cmd
docker compose up --build -d
docker compose ps
```

初回起動時はCLIPモデルの重みをダウンロードするため、判定できるまで少し時間がかかります。重みは `backend/.model_cache` に保存され、コンテナを作り直しても残ります。

### アクセス先

| サービス | 接続先 |
|---|---|
| フロントエンド | http://localhost:5173 |
| バックエンド | http://localhost:8000 |
| APIドキュメント | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |

| ページ | URL |
|---|---|
| トップ | `/` |
| お絵描き | `/draw` |
| 3D美術館 | `/gallary` |
| 部屋一覧 | `/rooms` |

## API

| メソッド | パス | 内容 |
|---|---|---|
| POST | `/api/drawings/upload` | 画像とタイトルを受け取り、判定して保存する |
| GET | `/api/drawings/` | 作品一覧（新しい順） |
| GET | `/api/drawings/rooms` | ラベルごとにグループ化した作品一覧 |
| GET | `/api/drawings/{id}/image` | 作品画像 |
| GET | `/api/drawings/db-check` | DB接続確認 |

分類に失敗してもアップロード自体は成功し、ラベルなし（わからない部屋）として保存されます。

## 学習済み分類器について

QuickDraw分類器は、Colab（GPU）で学習し、重みだけを `quickdraw_classifier.npz`（coef / intercept / classes）として保存しています。推論側にscikit-learnは不要です。

使う場合は、ファイルを `backend/quickdraw_classifier.npz` に配置してバックエンドを再起動してください。ファイルが無い場合や、CLIPの次元と合わない場合は、自動でゼロショット分類のみで動作します。

学習スクリプトは `backend/train_quickdraw.py` です。QuickDrawの各カテゴリの絵をCLIPでベクトル化し、ロジスティック回帰を学習します。学習側と推論側でCLIPモデル（ViT-L-14 / laion2b_s32b_b82k）を揃える必要があります。

注意：QuickDrawの元データ（`quickdraw_data/*.npy`）は1カテゴリ数十MBあるため、Gitには含めないでください。

## 一時的な公開（Cloudflare Tunnel）

ブース展示では、Cloudflare Tunnelのクイックトンネルでフロントエンドを一時公開しました（無料・アカウント不要）。

`frontend/vite.config.ts` の `server` に公開ホストを許可します（先頭のドットが必要です）。

```ts
server: {
  allowedHosts: [".trycloudflare.com"],
  proxy: {
    "/api": {
      target: "http://backend:8000",
      changeOrigin: true,
    },
  },
},
```

```cmd
docker compose up -d --build frontend
cloudflared tunnel --url http://localhost:5173
```

表示された `https://xxxx.trycloudflare.com` が公開URLです。`/api` はViteのproxy経由でバックエンドに繋がるため、公開するのはフロントエンドだけで済みます。

URLを知っている人は誰でも投稿できるため、公開は必要な間だけにし、終わったら `Ctrl+C` で停止してください。URLは実行のたびに変わります。

## ディレクトリ構成

```text
.
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DrawingCanvas.tsx   # お絵描きキャンバス
│   │   │   ├── Gallery.tsx         # 3D美術館
│   │   │   └── RoomsPage.tsx       # 部屋一覧（ジャバラ表示）
│   │   ├── api/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   └── App.css
│   ├── vite.config.ts
│   └── Dockerfile
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── routers/
│   │   └── drawings.py             # 作品API
│   ├── services/
│   │   └── classifier.py           # CLIP判定（ゼロショット＋学習済み分類器）
│   ├── train_quickdraw.py          # QuickDraw分類器の学習
│   ├── quickdraw_classifier.npz    # 学習済み分類器の重み（任意配置）
│   ├── requirements.txt
│   ├── requirements.lock.txt
│   └── Dockerfile
├── compose.yaml
├── .env.example
└── README.md
```

## Docker操作

| コマンド | 用途 |
|---|---|
| `docker compose up -d` | 環境の起動 |
| `docker compose up --build -d` | 再構築・起動 |
| `docker compose down` | 環境の停止 |
| `docker compose ps` | 起動状態の確認 |
| `docker compose logs -f frontend` | フロントエンドのログ監視 |
| `docker compose logs -f backend` | バックエンドのログ監視 |
| `docker compose restart backend` | バックエンドの再起動 |

`docker compose down -v` はデータベースの保存データも削除するため、原則として使用しません。

DBの中身を確認する場合：

```cmd
docker compose exec db psql -U hackathon -d hackathon_db -c "SELECT count(*) FROM drawings;"
```

## 開発の記録

### 2026-12-19（1日目）

- Canvas描画からアップロード、CLIPゼロショット分類、PostgreSQL保存、作品一覧・画像取得APIまでの核を実装
- 色選択・消しゴム・undo・塗りつぶし・筆の太さ・タイトル入力・判定中表示・結果表示（部屋名＋top3）を実装
- 横長キャンバス＋右サイドパネルのレイアウトと、美術館寄せの見た目を調整
- 果物ラベルを追加し、描かれた部分の切り抜き＋白正方形パディングを導入
- Three.jsによる3D美術館を実装

### 2026-12-20（2日目）

- CLIPモデルをViT-L-14に変更
- QuickDrawの手描きデータで分類器を学習（Colab / GPU）し、確信度0.60以上でのみ採用する併用判定を実装
- ドラゴン・人魚・気球・ギターなど、QuickDrawにあるラベルを追加
- カラーピッカーを追加し、自由な色を選べるようにした
- canvasの長押しメニュー・ドラッグ・テキスト選択をページ全体で無効化
- 3D美術館にAIの判定結果を表示
- ラベルごとに作品を一覧表示する部屋一覧ページ（ジャバラ形式）を追加
- トップページのUIをカード形式に刷新
- Cloudflare Tunnelで一時公開し、QRコードで来場者のスマホから遊べるようにしてブース展示

## Git運用ルール

- mainブランチへの直接pushは原則禁止とする
- 作業内容に応じてブランチを作成する
- 作業完了後はPull Requestを作成し、マージ前にもう一人の担当者が確認する
- `.env` などの機密情報をコミットしない
- 大きなデータファイル（QuickDrawの `.npy`、モデルキャッシュ）をコミットしない
- 作業開始前に最新の変更を確認する
- 共通設定ファイルを変更する場合は事前に共有する

## 担当範囲

### フロントエンド担当

- React / TypeScript / Three.js
- UI・UX、3D美術館

### バックエンド担当

- FastAPI / PostgreSQL
- CLIPによる判定、QuickDraw分類器の学習

### 共同管理

- compose.yaml / .env.example / .gitignore / README.md
- API仕様

## 今後の展望

- 学習カテゴリを増やし、ゼロショット側のラベルとのカバー範囲を広げる
- 実際に描かれた絵で、学習版とゼロショット版の精度を比較して閾値を調整する
- SSEで新着作品を部屋一覧・美術館へリアルタイム反映する
- 判定できなかった絵や誤判定を集め、追加学習のデータとして活用する
- 常時公開できるホスティング構成への移行

## トラブルシューティング

### Docker Engineに接続できない

Docker Desktopが起動していることを確認してください。

```cmd
docker info
```

解決しない場合はDocker Desktopを終了し、以下を実行してから再起動してください（WSL上の作業も停止します）。

```cmd
wsl --shutdown
```

### 公開URLで「Blocked request」になる

`vite.config.ts` の `allowedHosts` に先頭ドット付きで `".trycloudflare.com"` が入っているか確認し、フロントエンドを再ビルドしてください。

### 判定が「わからない部屋」ばかりになる

確信度の閾値（0.35）に届いていない可能性があります。top3の確率を確認し、絵の描き方やラベルの追加で改善できないか検討してください。
