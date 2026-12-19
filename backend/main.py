from fastapi import FastAPI
from routers import drawings
from database import create_tables

app = FastAPI(
    title="TyranoCup Hackathon API",
    description="描いた絵を記録・展示するアプリのバックエンド",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    create_tables()

app.include_router(drawings.router)

@app.get("/")
def root():
    return {
        "message": "Backend is running!"
    }