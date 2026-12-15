from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from fontTools.ttLib import TTFont

assets = {
    "type": ("DVQYVosZ", "NType 82 Regular"),
    "headline": ("CuLfowT-", "NType 82 Headline"),
    "dot": ("DGPYmcrD", "Ndot 55"),
    "bold": ("N-y3JE9A", "Ndot 57"),
    "mono": ("BWkDlTmv", "Lettera Mono LL"),
}


def prepare():
    directory = Path(__file__).resolve().parent / "fonts"
    directory.mkdir(exist_ok=True)
    base = "https://cdn.shopify.com/oxygen-v2/43495/38485/80939/5382217/assets/"
    for key, (asset, name) in assets.items():
        output = directory / (key + ".otf")
        if output.exists():
            continue
        with urlopen(base + asset + ".woff2", timeout=30) as data:
            font = TTFont(BytesIO(data.read()))
        if font["name"].getDebugName(4) != name:
            raise ValueError(name)
        font.flavor = None
        font.save(output)


if __name__ == "__main__":
    prepare()
