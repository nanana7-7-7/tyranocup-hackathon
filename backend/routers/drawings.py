from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_connection

router=APIRouter(
    prefix="/api/drawings",
    tags=["drawings"]
)

class DrawingCreate(BaseModel):
    title: str
    image_path: str
    predicted_label: str | None = None

@router.post("/")
def create_drawing(drawing: DrawingCreate):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO drawings
                    (title, image_path, predicted_label)
                    VALUES (%s,%s,%s)
                    RETURNING id, title, image_path, predicted_label, created_at;
                    """,
                    (
                        drawing.title,
                        drawing.image_path,
                        drawing.predicted_label
                    )
                )

                result=cur.fetchone()
        return {
            "id": result[0],
            "title": result[1],
            "image_path": result[2],
            "predicted_label": result[3],
            "created_at": result[4]
        }
    except Exception as e:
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
            "predicted_label": row[3],
            "create_at": row[4]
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