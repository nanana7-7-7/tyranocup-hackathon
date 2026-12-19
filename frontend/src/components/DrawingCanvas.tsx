import { useRef, useEffect } from "react";
import type { PointerEvent } from "react";

export default function DrawingCanvas() {
    const canvasRef = useRef<HTMLCanvasElement>(null);
    const isDrawing = useRef(false);

    // Canvasの初期化
    useEffect(() => {
        clearCanvas();
    }, []);

    // Canvas上の座標を取得
    const getPosition = (e: PointerEvent<HTMLCanvasElement>) => {
        const canvas = e.currentTarget;
        const rect = canvas.getBoundingClientRect();

        return {
            x: (e.clientX - rect.left) * (canvas.width / rect.width),
            y: (e.clientY - rect.top) * (canvas.height / rect.height),
        };
    };

    // 描画開始
    const startDrawing = (e: PointerEvent<HTMLCanvasElement>) => {
        if (isDrawing.current || !e.isPrimary) return;

        const ctx = canvasRef.current?.getContext("2d");
        if (!ctx) return;

        e.currentTarget.setPointerCapture(e.pointerId);

        const { x, y } = getPosition(e);

        isDrawing.current = true;

        ctx.strokeStyle = "black";
        ctx.lineWidth = 8;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x + 0.01, y);
        ctx.stroke();
    };

    // 描画中
    const draw = (e: PointerEvent<HTMLCanvasElement>) => {
        if (!isDrawing.current || !e.isPrimary) return;

        const ctx = canvasRef.current?.getContext("2d");
        if (!ctx) return;

        const { x, y } = getPosition(e);

        ctx.lineTo(x, y);
        ctx.stroke();
    };

    // 描画終了
    const stopDrawing = (e: PointerEvent<HTMLCanvasElement>) => {
        if (!e.isPrimary) return;
        isDrawing.current = false;
    };

    // 全消去
    const clearCanvas = () => {
        const canvas = canvasRef.current;
        const ctx = canvas?.getContext("2d");

        if (!canvas || !ctx) return;

        ctx.fillStyle = "white";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
    };

    // CanvasをPNG画像に変換する
    const sendImage = () => {
        const canvas = canvasRef.current;

        if (!canvas) return;

        canvas.toBlob(async (blob) => {
            if (!blob) return;
            
            const formData = new FormData();

            formData.append("title", "無題");
            formData.append("image", blob, "drawing.png");

            try {
                const response = await fetch("/api/drawings/upload", {
                    method: "POST",
                    body: formData,
                });

                if (!response.ok) {
                    throw new Error(`HTTP Error: ${response.status}`);
                }
            } catch (error) {
                console.error(error);
                alert("画像の送信に失敗しました。");
            }
        }, "image/png");
    };

    return (
        <div className="drawing-area">
            <canvas
                ref={canvasRef}
                width={512}
                height={512}
                onPointerDown={startDrawing}
                onPointerMove={draw}
                onPointerUp={stopDrawing}
                onPointerCancel={stopDrawing}
                onLostPointerCapture={stopDrawing}
            />

            <button onClick={clearCanvas}>全消去</button>
            <button onClick={sendImage}>作品の送信</button>
        </div>
    );
}