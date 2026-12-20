import type { PointerEvent } from "react";
import { useRef, useEffect, useState } from "react";

export default function DrawingCanvas() {
    const canvasRef = useRef<HTMLCanvasElement>(null);
    const isDrawing = useRef(false);
    const [color, setColor] = useState("#000000");
    const [tool, setTool] = useState<"pen" | "eraser" | "fill">("pen");
    const [brushSize, setBrushSize] = useState(8);
    const history = useRef<string[]>([]);
    const [title, setTitle] = useState("");
    const [sending, setSending] = useState(false);
    const [result, setResult] = useState<{
        id: number;
        predicted_label_ja: string | null;
        confidence: number;
        top3: { label_ja: string; prob: number }[];
    } | null>(null);

    // undo用に今の絵を保存する
    const saveHistory = () => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        history.current.push(canvas.toDataURL());
        if (history.current.length > 20) history.current.shift();
    };

    const undo = () => {
        const canvas = canvasRef.current;
        const prev = history.current.pop();
        if (!canvas || !prev) return;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;
        const img = new Image();
        img.onload = () => ctx.drawImage(img, 0, 0);
        img.src = prev;
    };

    const floodFill = (startX: number, startY: number, fillColor: string) => {
        const canvas = canvasRef.current;
        const ctx = canvas?.getContext("2d");
        if (!canvas || !ctx) return;

        const { width, height } = canvas;
        const imageData = ctx.getImageData(0, 0, width, height);
        const data = imageData.data;

        const x0 = Math.floor(startX);
        const y0 = Math.floor(startY);
        const startIndex = (y0 * width + x0) * 4;
        const target = [
            data[startIndex],
            data[startIndex + 1],
            data[startIndex + 2],
        ];

        const fill = [
            parseInt(fillColor.slice(1, 3), 16),
            parseInt(fillColor.slice(3, 5), 16),
            parseInt(fillColor.slice(5, 7), 16),
        ];

        // すでに同じ色なら何もしない
        if (target.every((v, i) => Math.abs(v - fill[i]) < 10)) return;

        const visited = new Uint8Array(width * height);
        const stack: [number, number][] = [[x0, y0]];

        const matches = (index: number) =>
            Math.abs(data[index] - target[0]) < 48 &&
            Math.abs(data[index + 1] - target[1]) < 48 &&
            Math.abs(data[index + 2] - target[2]) < 48;

        while (stack.length > 0) {
            const [x, y] = stack.pop()!;
            if (x < 0 || x >= width || y < 0 || y >= height) continue;

            const pos = y * width + x;
            if (visited[pos]) continue;
            visited[pos] = 1;

            const index = pos * 4;
            if (!matches(index)) continue;

            data[index] = fill[0];
            data[index + 1] = fill[1];
            data[index + 2] = fill[2];
            data[index + 3] = 255;

            stack.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
        }

        ctx.putImageData(imageData, 0, 0);
    };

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
        const { x, y } = getPosition(e);

        if (tool === "fill") {
            saveHistory();
            floodFill(x, y, color);
            return;
        }
        if (isDrawing.current || !e.isPrimary) return;

        const ctx = canvasRef.current?.getContext("2d");
        if (!ctx) return;

        e.currentTarget.setPointerCapture(e.pointerId);

        saveHistory();
        isDrawing.current=true;

        ctx.strokeStyle=tool==="eraser" ? "white" : color;
        ctx.lineWidth = tool === "eraser" ? brushSize * 3 : brushSize;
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
        if (!canvas || sending) return;
        
        setSending(true);
        setResult(null);

        canvas.toBlob(async (blob) => {
            if (!blob) {
                setSending(false);
                return;
            };
            
            const formData = new FormData();

            formData.append("title", title.trim() || "無題");
            formData.append("image", blob, "drawing.png");

            try {
                const response = await fetch("/api/drawings/upload", {
                    method: "POST",
                    body: formData,
                });

                if (!response.ok) {
                    throw new Error(`HTTP Error: ${response.status}`);
                }

                setResult(await response.json());
                clearCanvas();
                setTitle("");
                history.current=[];
            } catch (error) {
                console.error(error);
                alert("画像の送信に失敗しました。");
            } finally {
                setSending(false);
            }
        }, "image/png");
    };

    return (
        <div className="drawing-area">
            <div className="canvas-wrap">
                <div className="toolbar">
                    <button
                        onClick={() => setTool("pen")}
                        style={{ background: tool === "pen" ? "#e8dfc8" : undefined }}
                    >
                        ペン
                    </button>
                    <button
                        onClick={() => setTool(tool === "eraser" ? "pen" : "eraser")}
                        style={{ background: tool === "eraser" ? "#e8dfc8" : undefined }}
                    >
                        消しゴム
                    </button>
                    <button
                        onClick={() => setTool(tool === "fill" ? "pen" : "fill")}
                        style={{ background: tool === "fill" ? "#e8dfc8" : undefined }}
                    >
                        塗りつぶし
                    </button>
                    <button onClick={undo}>ひとつ戻る</button>
                    <button onClick={() => { saveHistory(); clearCanvas(); }}>全消去</button>
                    <label>
                        太さ
                        <input
                            type="range"
                            min={2}
                            max={40}
                            value={brushSize}
                            onChange={(e) => setBrushSize(Number(e.target.value))}
                        />
                        {brushSize}
                    </label>
                    <br></br>
                    {["#000000", "#e53935", "#fb8c00", "#fdd835",
                    "#43a047", "#1e88e5", "#8e24aa", "#6d4c41"].map((c) => (
                        <button
                            key={c}
                            className="color-button"
                            onClick={() => {
                                setColor(c);
                                if (tool === "eraser") setTool("pen");
                            }}
                            style={{
                                background: c,
                                border: color === c && tool === "pen" ? "3px solid #333" : "1px solid #ccc",
                            }}
                            aria-label={c}
                        />
                    ))}
                    <label className="color-picker">
                        自由な色
                        <input
                            type="color"
                            value={color}
                            onChange={(e) => {
                                setColor(e.target.value);
                                if (tool === "eraser") setTool("pen");
                            }}
                        />
                        {color}
                    </label>
                </div>
                <canvas
                    ref={canvasRef}
                    className="drawing-canvas"
                    width={960}
                    height={640}
                    onPointerDown={startDrawing}
                    onPointerMove={draw}
                    onPointerUp={stopDrawing}
                    onPointerCancel={stopDrawing}
                    onLostPointerCapture={stopDrawing}
                />
            </div>

            <aside className="side-panel">
                <input
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="作品のタイトル"
                    maxLength={100}
                />
                <button onClick={sendImage} disabled={sending}>
                    {sending ? "判定中…" : "作品の送信"}
                </button>

                {sending && <p>AIがどの部屋に飾るか考え中…</p>}

                {result && (
                    <div className="result">
                        <p>
                            {result.predicted_label_ja
                                ? `「${result.predicted_label_ja}の部屋」に飾りました！`
                                : "「わからない部屋」に飾りました！"}
                        </p>
                        <ul>
                            {result.top3.map((item) => (
                                <li key={item.label_ja}>
                                    {item.label_ja}: {Math.round(item.prob * 100)}%
                                </li>
                            ))}
                        </ul>

                        {result && (
                            <figure className="last-work">
                                <img
                                    src={`/api/drawings/${result.id}/image`}
                                    alt="送信した作品"
                                />
                                <figcaption>飾った作品</figcaption>
                            </figure>
                        )}
                    </div>
                )}
            </aside>
        </div>
    );
}