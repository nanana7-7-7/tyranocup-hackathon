"""QuickDrawの絵をCLIPでベクトル化し、分類器を学習する。"""
import os
import urllib.request
from pathlib import Path

os.environ.setdefault("HF_HOME", "/app/.model_cache")

import joblib
import numpy as np
import open_clip
import torch
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

# QuickDrawのカテゴリ名 -> アプリのラベル名
CATEGORIES = {
    "cat": "cat",
    "dog": "dog",
    "rabbit": "rabbit",
    "mouse": "mouse",
    "squirrel": "squirrel",
    "bear": "bear",
    "panda": "panda",
    "kangaroo": "kangaroo",
    "elephant": "elephant",
    "lion": "lion",
    "tiger": "tiger",
    "giraffe": "giraffe",
    "zebra": "zebra",
    "horse": "horse",
    "cow": "cow",
    "sheep": "sheep",
    "pig": "pig",
    "monkey": "monkey",
    "raccoon": "raccoon",
    "hedgehog": "hedgehog",
    "bat": "bat",
    "camel": "camel",
    "rhinoceros": "rhinoceros",
    "owl": "owl",
    "penguin": "penguin",
    "parrot": "parrot",
    "duck": "duck",
    "swan": "swan",
    "flamingo": "flamingo",
    "fish": "fish",
    "shark": "shark",
    "octopus": "octopus",
    "crab": "crab",
    "lobster": "lobster",
    "snail": "snail",
    "sea turtle": "sea_turtle",
    "snake": "snake",
    "crocodile": "crocodile",
    "frog": "frog",
    "butterfly": "butterfly",
    "bee": "bee",
    "ant": "ant",
    "spider": "spider",
    "scorpion": "scorpion",
    "flower": "flower",
    "tree": "tree",
    "cactus": "cactus",
    "mushroom": "mushroom",
    "sun": "sun",
    "moon": "moon",
    "star": "star",
    "cloud": "cloud",
    "rainbow": "rainbow",
    "mountain": "mountain",
    "ocean": "ocean",
    "house": "house",
    "castle": "castle",
    "car": "car",
    "bicycle": "bicycle",
    "train": "train",
    "airplane": "airplane",
    "chair": "chair",
    "table": "table",
    "bed": "bed",
    "book": "book",
    "clock": "clock",
    "umbrella": "umbrella",
    "backpack": "backpack",
    "cup": "cup",
    "apple": "apple",
    "banana": "banana",
    "strawberry": "strawberry",
    "grapes": "grape",
    "pear": "pear",
    "watermelon": "watermelon",
    "pineapple": "pineapple",
    "blueberry": "blueberry",
    "cake": "cake",
    "pizza": "pizza",
    "bread": "bread",
}

SAMPLES_PER_CATEGORY = 200
DATA_DIR = Path("quickdraw_data")
DATA_DIR.mkdir(exist_ok=True)

device = "cuda" if torch.cuda.is_available() else "cpu"
model, _, preprocess = open_clip.create_model_and_transforms(
    "ViT-L-14", pretrained="laion2b_s32b_b82k"
)

model = model.to(device).eval()


def download(category: str) -> np.ndarray:
    path = DATA_DIR / f"{category}.npy"
    if path.exists():
        try:
            return np.load(path)
        except Exception:
            path.unlink()  # 壊れていたら消して取り直す

    url = (
        "https://storage.googleapis.com/quickdraw_dataset/"
        f"full/numpy_bitmap/{urllib.parse.quote(category)}.npy"
    )
    print(f"downloading {category}...")
    tmp_path = path.with_suffix(".tmp")
    urllib.request.urlretrieve(url, tmp_path)
    tmp_path.rename(path)
    return np.load(path)


def embed(images: np.ndarray) -> np.ndarray:
    """28x28白黒画像の配列をCLIPベクトルにする。"""
    vectors = []
    batch = []
    for image in images:
        # 白背景・黒線に反転して拡大
        pil = Image.fromarray(255 - image.reshape(28, 28)).convert("RGB")
        batch.append(preprocess(pil))
        if len(batch) == 64:
            vectors.append(encode_batch(batch))
            batch = []
    if batch:
        vectors.append(encode_batch(batch))
    return np.concatenate(vectors)


def encode_batch(batch: list) -> np.ndarray:
    x = torch.stack(batch).to(device)
    with torch.no_grad():
        features = model.encode_image(x)
        features = features / features.norm(dim=-1, keepdim=True)
    return features.cpu().numpy().astype(np.float32)


def main():
    cache_path = DATA_DIR / "embeddings.npz"
    if cache_path.exists():
        cache = np.load(cache_path)
        X, y = cache["X"], cache["y"]
    else:
        all_X, all_y = [], []
        for category, label in CATEGORIES.items():
            images = download(category)[:SAMPLES_PER_CATEGORY]
            print(f"embedding {category}: {len(images)}")
            all_X.append(embed(images))
            all_y.extend([label] * len(images))
        X = np.concatenate(all_X)
        y = np.array(all_y)
        np.savez(cache_path, X=X, y=y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    clf = LogisticRegression(max_iter=1000, n_jobs=-1)
    clf.fit(X_train, y_train)
    print(f"accuracy: {clf.score(X_test, y_test):.3f}")

    joblib.dump(clf, "quickdraw_classifier.joblib")
    print("saved: quickdraw_classifier.joblib")


if __name__ == "__main__":
    main()