import * as THREE from "three";

export function createArtworkLabel(
  title: string,
  predictedLabel: string | null
) {
  // Canvasの生成
  const canvas = document.createElement("canvas");

  canvas.width = 1024;
  canvas.height = 256;

  const ctx = canvas.getContext("2d");

  if (!ctx) {
    throw new Error("Failed to create artwork label");
  }

  // 背景
  ctx.fillStyle = "#f5f1e8";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // 外枠
  ctx.strokeStyle = "#b0a28e";
  ctx.lineWidth = 8;
  ctx.strokeRect(4, 4, canvas.width - 8, canvas.height - 8);

  // 文字の配置
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";

  // 作品名
  ctx.fillStyle = "#222222";
  ctx.font = "bold 64px sans-serif";

  ctx.fillText(
    title,
    canvas.width / 2,
    80,
    canvas.width - 80
  );

  // AI判別結果
  ctx.fillStyle = "#666666";
  ctx.font = "44px sans-serif";

  ctx.fillText(
    `AI判別：${predictedLabel ?? "未判別"}`,
    canvas.width / 2,
    180,
    canvas.width - 80
  );

  // Canvasをテクスチャに変換
  const texture = new THREE.CanvasTexture(canvas);

  texture.colorSpace = THREE.SRGBColorSpace;

  // プレートの形状
  const geometry = new THREE.PlaneGeometry(1.6, 0.4);

  // プレートの材質
  const material = new THREE.MeshBasicMaterial({
    map: texture,
  });

  // メッシュの生成
  const label = new THREE.Mesh(geometry, material);

  return label;
}