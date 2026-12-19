import os
import uuid

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from pydantic import BaseModel
from database import get_connection
from services.classifier import classify_image
from services.classifier import classify_image, LABELS_JA

router=APIRouter(
    prefix="/api/drawings",
    tags=["drawings"]
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_drawing(
    title: str=Form(...),
    image: UploadFile=File(...)
):
    # 画像形式の確認
    allowed_types={
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp"
    }

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="JPEG, PNG, WebP形式の画像を送信してください"
        )

    # 一意なファイル名を生成
    extension = allowed_types[image.content_type]
    filename = f"{uuid.uuid4().hex}{extension}"
    image_path= os.path.join(UPLOAD_DIR, filename)

    try:
        # 画像ファイルを保存
        with open(image_path, "wb") as f:
            while chunk := await image.read(1024 * 1024):
                f.write(chunk)

        # CLIPで分類(失敗してもアップロード自体は成功させる)
        try:
            prediction = await run_in_threadpool(classify_image, image_path)
        except Exception as e:
            print(f"classify failed: {e}")
            prediction = {"label": None, "confidence": 0.0, "top3": []}

        # DBに画像情報を保存
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO drawings
                    (title, image_path, predicted_label)
                    VALUES (%s,%s,%s)
                    RETURNING id, title, image_path, predicted_label, created_at;
                    """,
                    (title, image_path, prediction["label"])
                )
                result=cur.fetchone()

        return {
            "id": result[0],
            "title": result[1],
            "image_path": result[2],
            "predicted_label": result[3],
            "created_at": result[4],
            "confidence": prediction["confidence"],
            "top3": prediction["top3"],
            "predicted_label_ja": LABELS_JA.get(result[3], result[3])
        }
    except Exception as e:
        # DB登録に失敗した場合は保存した画像を削除
        if os.path.exists(image_path):
            os.remove(image_path)

        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
def get_drawings():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, title, image_path, predicted_label, created_at
                FROM drawings
                ORDER BY created_at DESC;
            """)

            results = cur.fetchall()
    return [
        {
            "id": row[0],
            "title": row[1],
            "image_path": row[2],
            "image_url": f"/api/drawings/{row[0]}/image",
            "predicted_label": row[3],
            "predicted_label_ja": LABELS_JA.get(row[3], row[3]),
            "created_at": row[4]
        }
        for row in results
    ]

@router.get("/db-check")
def check_database():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur: 
                cur.execute("SELECT 1")
                result = cur.fetchone()

        return {
            "status": "success",
            "database": result[0]
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@router.get("/{drawing_id}/image")
def get_drawing_image(drawing_id: int):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            "SELECT image_path FROM drawings WHERE id = %s",
            (drawing_id,)
        )

        result = cur.fetchone()

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Drawing not found"
            )

        image_path = result[0]

        if not os.path.isfile(image_path):
            raise HTTPException(
                status_code=404,
                detail="Image file not found"
            )

        return FileResponse(image_path)

    finally:
        cur.close()
        conn.close()

@router.get("/rooms")
def get_rooms():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, title, predicted_label, created_at
                FROM drawings
                ORDER BY created_at DESC;
            """)
            results = cur.fetchall()

    rooms = {}
    for row in results:
        label = row[2]
        if label not in rooms:
            rooms[label] = {
                "label": label,
                "label_ja": LABELS_JA.get(label, label) or "わからない部屋",
                "drawings": []
            }
        rooms[label]["drawings"].append({
            "id": row[0],
            "title": row[1],
            "image_url": f"/api/drawings/{row[0]}/image",
            "created_at": row[3]
        })

    return sorted(
        rooms.values(),
        key=lambda room: len(room["drawings"]),
        reverse=True
    )