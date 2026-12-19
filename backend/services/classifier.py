"""CLIP によるゼロショット画像分類。

絵を CLIP で512次元のベクトルにし、ラベル文("a drawing of a cat" など)の
ベクトルとの近さを softmax で確率にして、最も近いラベルを返す。
"""
import os
import threading

# モデルの重みの保存先。compose の ./backend:/app バインドマウント内なので、
# コンテナを作り直してもホスト側(backend/.model_cache)に残る。
# huggingface_hub は import 時に読むので、open_clip の import より前に設定する。
os.environ.setdefault("HF_HOME", "/app/.model_cache")

import numpy as np  # noqa: E402
import open_clip  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

MODEL_NAME = "ViT-B-32"
PRETRAINED = "laion2b_s34b_b79k"
LOGIT_SCALE = 100.0           # CLIP が学習時に使った温度。差を広げて確率にする
CONFIDENCE_THRESHOLD = 0.35   # これ未満は「わからない」(label=None)

# 日本語ではなく英語で書く(このモデルは英語中心)
LABELS = {
    "cat": "a drawing of a cat",
    "dog": "a drawing of a dog",
    "fish": "a drawing of a fish",
    "bird": "a drawing of a bird",
    "house": "a drawing of a house",
    "car": "a drawing of a car",
    "flower": "a drawing of a flower",
    "sun": "a drawing of the sun",
}

_state: dict = {}
_lock = threading.Lock()


def load_model() -> dict:
    """モデルを1回だけ読み込む。ラベル文のベクトルも、ここで1回だけ計算する。"""
    with _lock:
        if "model" not in _state:
            model, _, preprocess = open_clip.create_model_and_transforms(
                MODEL_NAME, pretrained=PRETRAINED
            )
            model.eval()
            tokenizer = open_clip.get_tokenizer(MODEL_NAME)
            names = list(LABELS)
            with torch.no_grad():
                t = model.encode_text(tokenizer([LABELS[n] for n in names]))
                t = t / t.norm(dim=-1, keepdim=True)
            _state.update(
                model=model,
                preprocess=preprocess,
                names=names,
                text_vecs=t.numpy().astype(np.float32),
            )
    return _state


def _to_rgb(img: Image.Image) -> Image.Image:
    """透過PNGは白背景に合成する(そのまま変換すると背景が黒になる)。"""
    img = img.convert("RGBA")
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    return Image.alpha_composite(bg, img).convert("RGB")


def _softmax(logits: np.ndarray) -> np.ndarray:
    e = np.exp(logits - logits.max())  # 最大値を引いてオーバーフローを防ぐ
    return e / e.sum()


def classify_image(path: str) -> dict:
    """画像ファイルを分類する。

    戻り値: {"label": str | None, "confidence": float, "top3": [{"label", "prob"}]}
    確信度が CONFIDENCE_THRESHOLD 未満なら label は None(= わからない)。
    """
    s = load_model()
    img = _to_rgb(Image.open(path))
    with torch.no_grad():
        x = s["preprocess"](img).unsqueeze(0)
        f = s["model"].encode_image(x)
        f = f / f.norm(dim=-1, keepdim=True)
    img_vec = f[0].numpy().astype(np.float32)

    probs = _softmax(LOGIT_SCALE * (s["text_vecs"] @ img_vec))
    order = np.argsort(-probs)[:3]
    top3 = [{"label": s["names"][i], "prob": round(float(probs[i]), 3)} for i in order]
    best = top3[0]
    return {
        "label": best["label"] if best["prob"] >= CONFIDENCE_THRESHOLD else None,
        "confidence": best["prob"],
        "top3": top3,
    }
