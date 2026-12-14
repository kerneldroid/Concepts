from PIL import Image, ImageDraw, ImageFont
import numpy as np
from functools import lru_cache
from math import *
from shots import sm, sat
from pathlib import Path

DOT = "fonts/Ndot-55.otf"
SER = "fonts/NType82-Headline.otf"
MON = "fonts/LetteraMonoLL-Regular.otf"
DARK = (17, 17, 18)
LIGHT = (249, 248, 246)
ORANGE = (249, 74, 4)


@lru_cache(maxsize=24)
def titlemask(name, size, txt):
    if not Path(name).is_file():
        mask = Path("assets/titles") / ("%d-%s.png" % (size, txt.replace(" ", "-")))
        if not mask.is_file():
            raise FileNotFoundError(
                "Install the matching font in video/fonts to change title text: " + name
            )
        with Image.open(mask) as img:
            return img.convert("L")
    s = 4
    ff = ImageFont.truetype(name, size * s)
    a, b, c, d = ff.getbbox(txt)
    im = Image.new("L", (c - a + 16, d - b + 16))
    ImageDraw.Draw(im).text((8 - a, 8 - b), txt, font=ff, fill=255)
    im = im.crop(im.getbbox())
    return im.resize(
        (round(im.width / s), round(im.height / s)), Image.Resampling.LANCZOS
    )


def paint(im, n):
    def put(name, size, txt, x, y, col=DARK, progress=1, delta=0, effect=0):
        if progress <= 0:
            return
        a = titlemask(name, size, txt)
        u = sat(progress)
        w, h = a.size
        if u < 1:
            if effect:
                yy, xx = np.mgrid[:h, :w]
                dots = ((xx // 5) * 47 + (yy // 5) * 31) % 17
                m = (
                    np.clip(u * 1.48 - xx / w * 0.72 - dots * 0.019 - 0.04, 0, 0.105)
                    / 0.105
                )
                a = Image.fromarray(np.uint8(np.array(a) * m))
            else:
                a = a.point(lambda z: z * sm(u * 1.3))
            y += delta * (1 - u) ** 3
        x = round(x)
        y = round(y)
        im.paste(col, (x, y, x + w, y + h), a)

    if 600 <= n < 780:
        k = (n - 600) // 60
        col = LIGHT if k == 2 else DARK
        t = (n - 600) % 60
        s = ["Chalk", "Signal", "Ink"][k]
        put(DOT, 48, "CMF PHONE LOOP", 175, 427, col, (n - 599) / 14, effect=1)
        put(SER, 177, s, 170, 503, col, (t + 3) / 12, delta=41)
    elif n >= 963:
        u = (n - 992) / 15
        put(DOT, 74, "CMF PHONE", 1264, 365, DARK, u, effect=1)
        put(SER, 220, "Loop", 1255, 449, DARK, (n - 997) / 14, delta=36)
        put(MON, 27, "INDEPENDENT CONCEPT", 1265, 715, DARK, (n - 1004) / 13, delta=7)
    return im
