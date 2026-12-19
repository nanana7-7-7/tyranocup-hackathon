from fastapi import FastAPI
from routers import drawings
from database import create_tables
from services.classifier import load_model

app = FastAPI(
    title="TyranoCup Hackathon API",
    description="描いた絵を記録・展示するアプリのバックエンド",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    create_tables()
    # 初回リクエストが遅くならないよう、起動時にCLIPを読み込む
    # (初回はモデルのダウンロードで数分かかる。失敗してもAPI自体は起動する)
    try:
        load_model()
    except Exception as e:
        print(f"model preload failed: {e}")

app.include_router(drawings.router)

@app.get("/")
def root():
    return {
        "message": "Backend is running!"
    }