"""CLIP による画像分類。

絵を CLIP でベクトルにし、ラベル文("a drawing of a cat" など)の
ベクトルとの近さを softmax で確率にして、最も近いラベルを返す。
QuickDrawで学習した分類器ファイルがあれば、その確信度が高いときだけ
学習側の判定を採用し、それ以外はゼロショット分類にフォールバックする。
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

MODEL_NAME = "ViT-L-14"
PRETRAINED = "laion2b_s32b_b82k"
LOGIT_SCALE = 100.0           # CLIP が学習時に使った温度。差を広げて確率にする
CONFIDENCE_THRESHOLD = 0.35   # これ未満は「わからない」(label=None)
TRAINED_THRESHOLD = 0.60      # 学習側を採用する確信度の下限

# QuickDrawで学習した分類器（backend/quickdraw_classifier.npz）
# 無ければゼロショット分類のみで動く
_NPZ_PATH = os.path.join(
    os.path.dirname(__file__), "..", "quickdraw_classifier.npz"
)
try:
    _trained = np.load(_NPZ_PATH) if os.path.exists(_NPZ_PATH) else None
except Exception as e:
    print(f"trained classifier load failed: {e}")
    _trained = None

# 日本語ではなく英語で書く(このモデルは英語中心)

LABELS = {
    # =========================
    # 哺乳類
    # =========================
    "cat": "a drawing of a cat",
    "dog": "a drawing of a dog",
    "rabbit": "a drawing of a rabbit",
    "hamster": "a drawing of a hamster",
    "mouse": "a drawing of a mouse",
    "rat": "a drawing of a rat",
    "squirrel": "a drawing of a squirrel",
    "fox": "a drawing of a fox",
    "wolf": "a drawing of a wolf",
    "bear": "a drawing of a bear",
    "polar_bear": "a drawing of a polar bear",
    "panda": "a drawing of a panda",
    "koala": "a drawing of a koala",
    "kangaroo": "a drawing of a kangaroo",
    "elephant": "a drawing of an elephant",
    "lion": "a drawing of a lion",
    "tiger": "a drawing of a tiger",
    "leopard": "a drawing of a leopard",
    "cheetah": "a drawing of a cheetah",
    "giraffe": "a drawing of a giraffe",
    "zebra": "a drawing of a zebra",
    "horse": "a drawing of a horse",
    "donkey": "a drawing of a donkey",
    "cow": "a drawing of a cow",
    "bull": "a drawing of a bull",
    "sheep": "a drawing of a sheep",
    "goat": "a drawing of a goat",
    "pig": "a drawing of a pig",
    "wild_boar": "a drawing of a wild boar",
    "deer": "a drawing of a deer",
    "moose": "a drawing of a moose",
    "reindeer": "a drawing of a reindeer",
    "monkey": "a drawing of a monkey",
    "gorilla": "a drawing of a gorilla",
    "chimpanzee": "a drawing of a chimpanzee",
    "orangutan": "a drawing of an orangutan",
    "sloth": "a drawing of a sloth",
    "otter": "a drawing of an otter",
    "beaver": "a drawing of a beaver",
    "raccoon": "a drawing of a raccoon",
    "skunk": "a drawing of a skunk",
    "hedgehog": "a drawing of a hedgehog",
    "bat": "a drawing of a bat",
    "mole": "a drawing of a mole",
    "meerkat": "a drawing of a meerkat",
    "camel": "a drawing of a camel",
    "llama": "a drawing of a llama",
    "hippopotamus": "a drawing of a hippopotamus",
    "rhinoceros": "a drawing of a rhinoceros",
    "degu": "a drawing of a degu",
    "ferret": "a drawing of a ferret",
    "seal": "a drawing of a seal",
    "sea_lion": "a drawing of a sea lion",
    "walrus": "a drawing of a walrus",
    "dolphin": "a drawing of a dolphin",
    "whale": "a drawing of a whale",
    "orca": "a drawing of an orca",
    "manatee": "a drawing of a manatee",

    # =========================
    # 鳥類
    # =========================
    "parrot": "a drawing of a parrot",
    "penguin": "a drawing of a penguin",
    "owl": "a drawing of an owl",
    "eagle": "a drawing of an eagle",
    "hawk": "a drawing of a hawk",
    "falcon": "a drawing of a falcon",
    "crow": "a drawing of a crow",
    "raven": "a drawing of a raven",
    "sparrow": "a drawing of a sparrow",
    "pigeon": "a drawing of a pigeon",
    "dove": "a drawing of a dove",
    "duck": "a drawing of a duck",
    "goose": "a drawing of a goose",
    "swan": "a drawing of a swan",
    "chicken": "a drawing of a chicken",
    "rooster": "a drawing of a rooster",
    "flamingo": "a drawing of a flamingo",
    "peacock": "a drawing of a peacock",
    "ostrich": "a drawing of an ostrich",
    "toucan": "a drawing of a toucan",
    "hummingbird": "a drawing of a hummingbird",
    "woodpecker": "a drawing of a woodpecker",
    "kingfisher": "a drawing of a kingfisher",
    "pelican": "a drawing of a pelican",
    "seagull": "a drawing of a seagull",
    "crane_bird": "a drawing of a crane bird",
    "stork": "a drawing of a stork",
    "turkey": "a drawing of a turkey",
    "quail": "a drawing of a quail",

    # =========================
    # 魚類・海の生き物
    # =========================
    "goldfish": "a drawing of a goldfish",
    "koi": "a drawing of a koi fish",
    "shark": "a drawing of a shark",
    "hammerhead_shark": "a drawing of a hammerhead shark",
    "whale_shark": "a drawing of a whale shark",
    "ray": "a drawing of a stingray",
    "clownfish": "a drawing of a clownfish",
    "tuna": "a drawing of a tuna",
    "salmon": "a drawing of a salmon",
    "eel": "a drawing of an eel",
    "octopus": "a drawing of an octopus",
    "squid": "a drawing of a squid",
    "jellyfish": "a drawing of a jellyfish",
    "crab": "a drawing of a crab",
    "lobster": "a drawing of a lobster",
    "shrimp": "a drawing of a shrimp",
    "starfish": "a drawing of a starfish",
    "seahorse": "a drawing of a seahorse",
    "sea_turtle": "a drawing of a sea turtle",
    "coral": "a drawing of coral",
    "clam": "a drawing of a clam",
    "snail": "a drawing of a snail",

    # =========================
    # 爬虫類・両生類
    # =========================
    "turtle": "a drawing of a turtle",
    "tortoise": "a drawing of a tortoise",
    "snake": "a drawing of a snake",
    "cobra": "a drawing of a cobra",
    "python_snake": "a drawing of a python snake",
    "lizard": "a drawing of a lizard",
    "gecko": "a drawing of a gecko",
    "chameleon": "a drawing of a chameleon",
    "iguana": "a drawing of an iguana",
    "crocodile": "a drawing of a crocodile",
    "alligator": "a drawing of an alligator",
    "tree_frog": "a drawing of a tree frog",
    "toad": "a drawing of a toad",
    "salamander": "a drawing of a salamander",
    "axolotl": "a drawing of an axolotl",

    # =========================
    # 昆虫・小さな生き物
    # =========================
    "butterfly": "a drawing of a butterfly",
    "moth": "a drawing of a moth",
    "bee": "a drawing of a bee",
    "bumblebee": "a drawing of a bumblebee",
    "wasp": "a drawing of a wasp",
    "ant": "a drawing of an ant",
    "ladybug": "a drawing of a ladybug",
    "beetle": "a drawing of a beetle",
    "stag_beetle": "a drawing of a stag beetle",
    "rhinoceros_beetle": "a drawing of a rhinoceros beetle",
    "dragonfly": "a drawing of a dragonfly",
    "grasshopper": "a drawing of a grasshopper",
    "cricket": "a drawing of a cricket",
    "mantis": "a drawing of a praying mantis",
    "cicada": "a drawing of a cicada",
    "firefly": "a drawing of a firefly",
    "spider": "a drawing of a spider",
    "scorpion": "a drawing of a scorpion",
    "centipede": "a drawing of a centipede",
    "millipede": "a drawing of a millipede",
    "caterpillar": "a drawing of a caterpillar",
    "earthworm": "a drawing of an earthworm",

    # =========================
    # 植物・自然
    # =========================
    "flower": "a drawing of a flower",
    "rose": "a drawing of a rose",
    "tulip": "a drawing of a tulip",
    "sunflower": "a drawing of a sunflower",
    "cherry_blossom": "a drawing of cherry blossoms",
    "tree": "a drawing of a tree",
    "pine_tree": "a drawing of a pine tree",
    "cactus": "a drawing of a cactus",
    "mushroom": "a drawing of a mushroom",
    "leaf": "a drawing of a leaf",
    "grass": "a drawing of grass",
    "sun": "a drawing of the sun",
    "moon": "a drawing of the moon",
    "star": "a drawing of a star",
    "cloud": "a drawing of a cloud",
    "rainbow": "a drawing of a rainbow",
    "mountain": "a drawing of a mountain",
    "volcano": "a drawing of a volcano",
    "river": "a drawing of a river",
    "ocean": "a drawing of the ocean",

    # =========================
    # 建物・乗り物・日用品・食べ物
    # =========================
    "house": "a drawing of a house",
    "castle": "a drawing of a castle",
    "school": "a drawing of a school",
    "car": "a drawing of a car",
    "bicycle": "a drawing of a bicycle",
    "train": "a drawing of a train",
    "airplane": "a drawing of an airplane",
    "ship": "a drawing of a ship",
    "chair": "a drawing of a chair",
    "table": "a drawing of a table",
    "bed": "a drawing of a bed",
    "sofa": "a drawing of a sofa",
    "book": "a drawing of a book",
    "clock": "a drawing of a clock",
    "umbrella": "a drawing of an umbrella",
    "backpack": "a drawing of a backpack",
    "cup": "a drawing of a cup",
    "smartphone": "a drawing of a smartphone",
    "apple": "a drawing of an apple",
    "banana": "a drawing of a banana",
    "cake": "a drawing of a cake",
    "pizza": "a drawing of a pizza",
    "bread": "a drawing of bread",

    # =========================
    # 果物
    # =========================
    "orange": "a drawing of an orange",
    "mandarin_orange": "a drawing of a mandarin orange",
    "lemon": "a drawing of a lemon",
    "grapefruit": "a drawing of a grapefruit",
    "strawberry": "a drawing of a strawberry",
    "grape": "a drawing of grapes",
    "peach": "a drawing of a peach",
    "pear": "a drawing of a pear",
    "watermelon": "a drawing of a watermelon",
    "melon": "a drawing of a melon",
    "pineapple": "a drawing of a pineapple",
    "mango": "a drawing of a mango",
    "kiwi_fruit": "a drawing of a kiwi fruit",
    "cherry": "a drawing of cherries",
    "blueberry": "a drawing of blueberries",
    "raspberry": "a drawing of raspberries",
    "persimmon": "a drawing of a persimmon",
    "fig": "a drawing of a fig",
    "plum": "a drawing of a plum",
    "apricot": "a drawing of an apricot",
    "avocado": "a drawing of an avocado",
    "coconut": "a drawing of a coconut",
    "papaya": "a drawing of a papaya",
    "dragon_fruit": "a drawing of a dragon fruit",
    "lychee": "a drawing of a lychee",
    "pomegranate": "a drawing of a pomegranate",

    # =========================
    # QuickDraw追加分
    # =========================
    "dragon": "a drawing of a dragon",
    "mermaid": "a drawing of a mermaid",
    "angel": "a drawing of an angel",
    "snowman": "a drawing of a snowman",
    "ice_cream": "a drawing of ice cream",
    "hamburger": "a drawing of a hamburger",
    "donut": "a drawing of a donut",
    "cookie": "a drawing of a cookie",
    "carrot": "a drawing of a carrot",
    "potato": "a drawing of a potato",
    "onion": "a drawing of an onion",
    "hot_air_balloon": "a drawing of a hot air balloon",
    "helicopter": "a drawing of a helicopter",
    "bus": "a drawing of a bus",
    "truck": "a drawing of a truck",
    "motorbike": "a drawing of a motorbike",
    "sailboat": "a drawing of a sailboat",
    "lighthouse": "a drawing of a lighthouse",
    "bridge": "a drawing of a bridge",
    "tent": "a drawing of a tent",
    "guitar": "a drawing of a guitar",
    "piano": "a drawing of a piano",
    "trumpet": "a drawing of a trumpet",
    "violin": "a drawing of a violin",
    "camera": "a drawing of a camera",
    "television": "a drawing of a television",
    "computer": "a drawing of a computer",
    "key": "a drawing of a key",
    "scissors": "a drawing of scissors",
    "eyeglasses": "a drawing of eyeglasses",
    "hat": "a drawing of a hat",
    "shoe": "a drawing of a shoe",
    "crown": "a drawing of a crown",
    "snowflake": "a drawing of a snowflake",
    "lightning": "a drawing of lightning",
}


# 英語ラベルを日本語表示に変換する辞書
LABELS_JA = {
    "cat": "猫",
    "dog": "犬",
    "rabbit": "ウサギ",
    "hamster": "ハムスター",
    "mouse": "ネズミ",
    "rat": "ドブネズミ",
    "squirrel": "リス",
    "fox": "キツネ",
    "wolf": "オオカミ",
    "bear": "クマ",
    "polar_bear": "ホッキョクグマ",
    "panda": "パンダ",
    "koala": "コアラ",
    "kangaroo": "カンガルー",
    "elephant": "ゾウ",
    "lion": "ライオン",
    "tiger": "トラ",
    "leopard": "ヒョウ",
    "cheetah": "チーター",
    "giraffe": "キリン",
    "zebra": "シマウマ",
    "horse": "ウマ",
    "donkey": "ロバ",
    "cow": "ウシ",
    "bull": "オス牛",
    "sheep": "ヒツジ",
    "goat": "ヤギ",
    "pig": "ブタ",
    "wild_boar": "イノシシ",
    "deer": "シカ",
    "moose": "ヘラジカ",
    "reindeer": "トナカイ",
    "monkey": "サル",
    "gorilla": "ゴリラ",
    "chimpanzee": "チンパンジー",
    "orangutan": "オランウータン",
    "sloth": "ナマケモノ",
    "otter": "カワウソ",
    "beaver": "ビーバー",
    "raccoon": "アライグマ",
    "skunk": "スカンク",
    "hedgehog": "ハリネズミ",
    "bat": "コウモリ",
    "mole": "モグラ",
    "meerkat": "ミーアキャット",
    "camel": "ラクダ",
    "llama": "リャマ",
    "hippopotamus": "カバ",
    "rhinoceros": "サイ",
    "degu": "デグー",
    "ferret": "フェレット",
    "seal": "アザラシ",
    "sea_lion": "アシカ",
    "walrus": "セイウチ",
    "dolphin": "イルカ",
    "whale": "クジラ",
    "orca": "シャチ",
    "manatee": "マナティー",

    "parrot": "オウム",
    "penguin": "ペンギン",
    "owl": "フクロウ",
    "eagle": "ワシ",
    "hawk": "タカ",
    "falcon": "ハヤブサ",
    "crow": "カラス",
    "raven": "ワタリガラス",
    "sparrow": "スズメ",
    "pigeon": "ハト",
    "dove": "ハト",
    "duck": "アヒル",
    "goose": "ガチョウ",
    "swan": "ハクチョウ",
    "chicken": "ニワトリ",
    "rooster": "オンドリ",
    "flamingo": "フラミンゴ",
    "peacock": "クジャク",
    "ostrich": "ダチョウ",
    "toucan": "オオハシ",
    "hummingbird": "ハチドリ",
    "woodpecker": "キツツキ",
    "kingfisher": "カワセミ",
    "pelican": "ペリカン",
    "seagull": "カモメ",
    "crane_bird": "ツル",
    "stork": "コウノトリ",
    "turkey": "七面鳥",
    "quail": "ウズラ",

    "goldfish": "金魚",
    "koi": "コイ",
    "shark": "サメ",
    "hammerhead_shark": "シュモクザメ",
    "whale_shark": "ジンベエザメ",
    "ray": "エイ",
    "clownfish": "カクレクマノミ",
    "tuna": "マグロ",
    "salmon": "サケ",
    "eel": "ウナギ",
    "octopus": "タコ",
    "squid": "イカ",
    "jellyfish": "クラゲ",
    "crab": "カニ",
    "lobster": "ロブスター",
    "shrimp": "エビ",
    "starfish": "ヒトデ",
    "seahorse": "タツノオトシゴ",
    "sea_turtle": "ウミガメ",
    "coral": "サンゴ",
    "clam": "ハマグリ",
    "snail": "カタツムリ",

    "turtle": "カメ",
    "tortoise": "リクガメ",
    "snake": "ヘビ",
    "cobra": "コブラ",
    "python_snake": "ニシキヘビ",
    "lizard": "トカゲ",
    "gecko": "ヤモリ",
    "chameleon": "カメレオン",
    "iguana": "イグアナ",
    "crocodile": "ワニ",
    "alligator": "アリゲーター",
    "tree_frog": "アマガエル",
    "toad": "ヒキガエル",
    "salamander": "サンショウウオ",
    "axolotl": "ウーパールーパー",

    "butterfly": "チョウ",
    "moth": "ガ",
    "bee": "ハチ",
    "bumblebee": "マルハナバチ",
    "wasp": "スズメバチ",
    "ant": "アリ",
    "ladybug": "テントウムシ",
    "beetle": "甲虫",
    "stag_beetle": "クワガタ",
    "rhinoceros_beetle": "カブトムシ",
    "dragonfly": "トンボ",
    "grasshopper": "バッタ",
    "cricket": "コオロギ",
    "mantis": "カマキリ",
    "cicada": "セミ",
    "firefly": "ホタル",
    "spider": "クモ",
    "scorpion": "サソリ",
    "centipede": "ムカデ",
    "millipede": "ヤスデ",
    "caterpillar": "イモムシ",
    "earthworm": "ミミズ",

    "flower": "花",
    "rose": "バラ",
    "tulip": "チューリップ",
    "sunflower": "ヒマワリ",
    "cherry_blossom": "桜",
    "tree": "木",
    "pine_tree": "松の木",
    "cactus": "サボテン",
    "mushroom": "キノコ",
    "leaf": "葉っぱ",
    "grass": "草",
    "sun": "太陽",
    "moon": "月",
    "star": "星",
    "cloud": "雲",
    "rainbow": "虹",
    "mountain": "山",
    "volcano": "火山",
    "river": "川",
    "ocean": "海",

    "house": "家",
    "castle": "城",
    "school": "学校",
    "car": "車",
    "bicycle": "自転車",
    "train": "電車",
    "airplane": "飛行機",
    "ship": "船",
    "chair": "椅子",
    "table": "テーブル",
    "bed": "ベッド",
    "sofa": "ソファ",
    "book": "本",
    "clock": "時計",
    "umbrella": "傘",
    "backpack": "リュック",
    "cup": "コップ",
    "smartphone": "スマートフォン",
    "apple": "リンゴ",
    "banana": "バナナ",
    "cake": "ケーキ",
    "pizza": "ピザ",
    "bread": "パン",

    "orange": "オレンジ",
    "mandarin_orange": "みかん",
    "lemon": "レモン",
    "grapefruit": "グレープフルーツ",
    "strawberry": "いちご",
    "grape": "ぶどう",
    "peach": "もも",
    "pear": "なし",
    "watermelon": "すいか",
    "melon": "メロン",
    "pineapple": "パイナップル",
    "mango": "マンゴー",
    "kiwi_fruit": "キウイ",
    "cherry": "さくらんぼ",
    "blueberry": "ブルーベリー",
    "raspberry": "ラズベリー",
    "persimmon": "かき",
    "fig": "いちじく",
    "plum": "すもも",
    "apricot": "あんず",
    "avocado": "アボカド",
    "coconut": "ココナッツ",
    "papaya": "パパイヤ",
    "dragon_fruit": "ドラゴンフルーツ",
    "lychee": "ライチ",
    "pomegranate": "ざくろ",

    "dragon": "ドラゴン",
    "mermaid": "人魚",
    "angel": "天使",
    "snowman": "雪だるま",
    "ice_cream": "アイスクリーム",
    "hamburger": "ハンバーガー",
    "donut": "ドーナツ",
    "cookie": "クッキー",
    "carrot": "にんじん",
    "potato": "じゃがいも",
    "onion": "たまねぎ",
    "hot_air_balloon": "気球",
    "helicopter": "ヘリコプター",
    "bus": "バス",
    "truck": "トラック",
    "motorbike": "バイク",
    "sailboat": "ヨット",
    "lighthouse": "灯台",
    "bridge": "橋",
    "tent": "テント",
    "guitar": "ギター",
    "piano": "ピアノ",
    "trumpet": "トランペット",
    "violin": "バイオリン",
    "camera": "カメラ",
    "television": "テレビ",
    "computer": "コンピューター",
    "key": "鍵",
    "scissors": "はさみ",
    "eyeglasses": "眼鏡",
    "hat": "帽子",
    "shoe": "靴",
    "crown": "王冠",
    "snowflake": "雪の結晶",
    "lightning": "雷",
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

    戻り値: {"label": str | None, "confidence": float,
             "top3": [{"label", "label_ja", "prob"}], "method": str}
    確信度が CONFIDENCE_THRESHOLD 未満なら label は None(= わからない)。
    学習済み分類器の確信度が TRAINED_THRESHOLD 以上なら学習側を採用し、
    それ以外はゼロショット分類を使う。
    """
    s = load_model()
    img = _to_rgb(Image.open(path))

    # 描かれた部分だけ切り取る
    arr = np.array(img)
    mask = (arr < 248).any(axis=2)
    if mask.any():
        ys, xs = np.where(mask)
        margin = 20
        x0 = max(xs.min() - margin, 0)
        x1 = min(xs.max() + margin, img.width)
        y0 = max(ys.min() - margin, 0)
        y1 = min(ys.max() + margin, img.height)
        img = img.crop((x0, y0, x1, y1))

    # 白い正方形に貼ってからCLIPに渡す（端が切り取られないように）
    size = max(img.size)
    padded = Image.new("RGB", (size, size), (255, 255, 255))
    padded.paste(img, ((size - img.width) // 2, (size - img.height) // 2))
    img = padded

    with torch.no_grad():
        x = s["preprocess"](img).unsqueeze(0)
        f = s["model"].encode_image(x)
        f = f / f.norm(dim=-1, keepdim=True)
    img_vec = f[0].numpy().astype(np.float32)

    # ゼロショット分類（全ラベル）
    probs = _softmax(LOGIT_SCALE * (s["text_vecs"] @ img_vec))
    names = s["names"]
    method = "zero_shot"

    # 学習済み分類器があり、次元が合っていて、確信度が高いときだけ採用
    if _trained is not None and _trained["coef"].shape[1] == img_vec.shape[0]:
        trained_logits = _trained["coef"] @ img_vec + _trained["intercept"]
        trained_probs = _softmax(trained_logits)
        if trained_probs.max() >= TRAINED_THRESHOLD:
            probs = trained_probs
            names = list(_trained["classes"])
            method = "trained"

    order = np.argsort(-probs)[:3]
    top3 = [
        {
            "label": names[i],
            "label_ja": LABELS_JA.get(names[i], names[i]),
            "prob": round(float(probs[i]), 3),
        }
        for i in order
    ]
    best = top3[0]
    return {
        "label": best["label"] if best["prob"] >= CONFIDENCE_THRESHOLD else None,
        "confidence": best["prob"],
        "top3": top3,
        "method": method,
    }
