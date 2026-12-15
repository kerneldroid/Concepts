import os
import subprocess as sp
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from project import project
from sequence import colors, cuts, dark, index, names, out, sat, sm

os.chdir(Path(__file__).resolve().parent)
W, H = 1920, 1080
ink = ["#35180f", "#271832", "#202515"]
accent = ["#ffb461", "#80ecd7", "#e2fd43"]
base = ["#c26a51", "#483650", "#dce6a5"]
alloy = ["#71362f", "#85708e", "#46513a"]
light = ["f7e6dd", "eae4f6", "f7f8e6"]
edge = ["bf6954", "9079a0", "a1ae71"]
bgdark = ["88301e", "543566", "58672e"]
white = "#fffaf4"


def rgb(v):
    return np.array(list(bytes.fromhex(v)), "f")


@lru_cache(50)
def font(s, n):
    return ImageFont.truetype("fonts/" + s + ".otf", int(n))


def title(im, txt, x, y, size, face, color, t=12, speed=1, anchor=0, mode="scan"):
    if t < 0:
        return
    ft = font(face, size)
    x = round(x - ft.getlength(txt) * anchor)
    t = min(t, 12)
    if mode == "type":
        txt = txt[: max(0, int(t * speed))]
        if txt:
            ImageDraw.Draw(im).text((x, y), txt, font=ft, anchor="lt", fill=color)
        return
    k = sat(t * speed / 9)
    bb = ft.getbbox(txt, anchor="lt")
    tw, th = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
    mask = Image.new("L", (tw, th))
    dy = round(th * (1 - out(k))) if mode == "rise" else 0
    ImageDraw.Draw(mask).text((2 - bb[0], 2 + dy), txt, font=ft, anchor="lt", fill=255)
    if k < 1 and mode == "scan":
        yy, xx = np.indices((th, tw))
        row = np.floor(yy / max(1, size / 10)).astype(int)
        fade = np.clip(12 * k - 6 * xx / tw - ((row * 4 + 3) % 7) * 0.78, 0, 1)
        mask = Image.fromarray((np.asarray(mask) * fade).astype("uint8"))
    im.paste(color, (x + bb[0] - 2, y - 2), mask)


def plus(d, x, y, r, c):
    d.line((x - r, y, x + r, y), c, 2)
    d.line((x, y - r, x, y + r), c, 2)


def dots(d, x, y, cols, rows, k, c, step=11):
    for j in range(rows):
        for l in range(cols):
            if j + l <= k:
                u, v = x + l * step, y + j * step
                d.ellipse((u - 2, v - 2, u + 2, v + 2), c)


def typepass(im, f):
    i = index(f)
    c = colors[i]
    a = cuts[i]
    h = f - a
    d = ImageDraw.Draw(im)
    cl = ink[c]
    if i in (0, 1, 2):
        if i == 0 or i == 1:
            x = 95
            y = 984
            d.ellipse((x - 6, y - 6, x + 6, y + 6), accent[c])
            title(
                im,
                f"00:{f // 30:02d}:{f % 30:02d}",
                x + 27,
                y - 8,
                22,
                "mono",
                white,
                f,
                2,
                mode="type",
            )
        else:
            dots(d, 89, 74, 6, 3, h + 2, accent[c], 13)
    if i == 3:
        title(im, "CMF PHONE", 366, 508, 92, "dot", cl, h, 1, anchor=0.5)
        title(im, "LOOP", 1548, 508, 92, "bold", cl, h - 3, 1, anchor=0.5)
    if i in [4, 5, 6]:
        for j in range(3):
            x = 90 + j * 23
            d.ellipse(
                (x - 6, 990, x + 6, 1002),
                fill=cl if j == i - 4 else None,
                outline=cl,
                width=2,
            )
    if i in (10, 12):
        plus(d, 98, 90, 9, cl)
        title(im, "LOOP MECHANISM", 133, 81, 24, "mono", cl, h, 2, mode="type")
        title(
            im,
            "Grip" if i == 10 else "Stand",
            89,
            133,
            86,
            "headline",
            cl,
            h - 2,
            1,
            mode="rise",
        )
    if i == 11:
        pt = project(f, 0, [(0, -18, 23.9), (0, -18, 7.36)])
        x, y = map(round, pt[0])
        y2 = round(pt[1, 1])
        g = accent[1]
        xe = 1422
        z = round(x + (xe - x) * out(h / 7))
        if h > 0:
            for xx in range(x + 32, z, 14):
                d.line((xx, y, xx + 5, y), g, 2)
            plus(d, x, y, 10, white)
        if h >= 4:
            ye = round(y + (y2 - y) * out((h - 4) / 7))
            d.line((xe, y, xe, ye), g, 2)
            for yy in (y, ye):
                d.line((xe - 14, yy, xe + 14, yy), g, 2)
            for jj in range(1, 10):
                yy = round(y + (y2 - y) * jj / 10)
                if yy < ye:
                    d.line((xe - (10 if jj == 5 else 5), yy, xe, yy), g, 2)
        title(
            im,
            "16.50 MM",
            1474,
            round((y + y2) / 2 - 20),
            55,
            "mono",
            white,
            h - 5,
            1.4,
            mode="type",
        )
    if i in (14, 15, 16):
        title(im, "0" + str(c + 1), 138, 374, 67, "dot", cl, h, 1.8)
        title(im, names[c].upper(), 134, 483, 148, "bold", cl, h - 1, 1.2)
        for j, color in enumerate([base[c], alloy[c], accent[c]]):
            x = 157 + j * 45
            r = round(15 * out((h - 4 - j) / 5))
            if r > 0:
                d.ellipse((x - r, 657 - r, x + r, 657 + r), color)
    if i == 18:
        cl = "#2c1512"
        title(im, "CMF PHONE", 1493, 379, 113, "dot", cl, h - 2, 1, anchor=0.5)
        title(im, "LOOP", 1493, 483, 164, "bold", cl, h - 5, 1, anchor=0.5)
        title(im, "R3.1", 1493, 665, 42, "dot", cl, h - 10, 1.7, anchor=0.5)
        title(
            im,
            "Sienna   /   Iolite   /   Sulfur",
            1493,
            739,
            29,
            "type",
            cl,
            h - 11,
            1.15,
            anchor=0.5,
            mode="rise",
        )
    return im


Y, X = np.mgrid[0:1:270j, 0:1:480j].astype("f")


@lru_cache(8)
def noise(seed):
    return (np.random.default_rng(seed).standard_normal((H, W)) * 0.87).astype("f")


def studio(i, t, f):
    c = colors[i]
    u = sm(t)
    cx = 0.31 + 0.26 * u if i not in (14, 15, 16, 18) else 0.60 + 0.08 * u
    if i in [4, 5, 6]:
        cx = 0.5
    if i in dark:
        rim = rgb(bgdark[c])
        shade = rgb(["0e0809", "0b0810", "0c100d"][c])
        if i == 13:
            rim = rgb("584644")
            shade = rgb("100c0d")
        lum = 0.92 * np.exp(-2.9 * ((X - cx) ** 2 * 1.44 + (Y - 0.81) ** 2)) + 0.15 * Y
        if i == 11:
            lum = 0.87 * np.exp(-3 * ((X - 0.39) ** 2 * 1.5 + (Y - 0.57) ** 2))
        a = shade + lum[:, :, None] * (rim - shade)
    else:
        a0 = rgb(light[c])
        a1 = rgb(edge[c])
        if i == 18:
            a1 = rgb("d69377")
            a0 = rgb("fff2e6")
        lum = (
            0.55 * np.exp(-2.6 * ((X - cx) ** 2 * 1.44 + (Y - 0.38) ** 2))
            + 0.43 * (1 - Y)
            + 0.12 * np.cos(3 * X - 1)
        )
        if i == 18:
            lum = (
                0.92
                - 0.45 * Y
                + 0.22 * X
                - 0.19 * np.exp(-8 * ((X - 0.23) ** 2 + (Y - 0.67) ** 2))
            )
        a = a1 + np.minimum(1, lum[:, :, None]) * (a0 - a1)
        if i in (3, 4, 5, 6, 12, 14, 15, 16, 18):
            x, sx, sy, y, strength = {
                3: (0.5, 0.102, 0.026, 0.951, 0.21),
                12: (0.5, 0.29, 0.037, 0.928, 0.24),
                18: (0.317, 0.211, 0.029, 0.903, 0.21),
            }.get(
                i,
                (0.683, 0.175, 0.033, 0.952, 0.19)
                if i >= 14
                else (0.5, 0.24, 0.043, 0.917, 0.19),
            )
            shadow = np.exp(-(((X - x) / sx) ** 2) - ((Y - y) / sy) ** 2)
            a *= 1 - strength * shadow[:, :, None]

    def full(z):
        return np.asarray(
            Image.fromarray(z.astype("f")).resize((W, H), Image.Resampling.BILINEAR)
        )

    n = noise(f % 8)
    return Image.merge(
        "RGB",
        [
            Image.fromarray(np.clip(full(a[:, :, j]) + n + 0.5, 0, 255).astype("uint8"))
            for j in range(3)
        ],
    )


def compose(f, tests=False):
    i = index(f)
    a, b = cuts[i : i + 2]
    t = (f - a) / (b - a - 1)
    p = Path("frames") / (f"{f:04d}.png")
    if tests and not p.exists():
        p = Path("checks") / p.name
    with Image.open(p) as plate:
        if not tests:
            assert plate.size == (1920, 1080) and plate.mode == "RGBA", p
        fg = plate.convert("RGBA")
        if tests:
            fg = fg.resize((W, H), Image.Resampling.LANCZOS)
    im = studio(i, t, f)
    im.paste(fg, (0, 0), fg.getchannel("A"))
    if i in dark:
        lut = [round(4 + 248 * (x / 255) ** 1.09) for x in range(256)]
        im = im.point(lut * 3)
        glow = (
            im.resize((480, 270))
            .point([max(0, int((x - 157) * 0.24)) for x in range(256)] * 3)
            .filter(ImageFilter.GaussianBlur(5))
        )
        im = ImageChops.add(im, glow.resize(im.size, Image.Resampling.BILINEAR))
    if f in [30, 150, 151, 180, 330, 450, 451]:
        r, g, b = im.split()
        dx = 2 if f in (151, 451) else 6
        r.paste(r.crop((dx, 0, W, H)), (0, 0))
        b.paste(b.crop((0, 0, W - dx, H)), (dx, 0))
        im = Image.merge("RGB", (r, g, b))
        im.paste(im.crop((0, 698, 1920 - dx * 4, 736)), (dx * 4, 698))
    if f in [60, 270, 480]:
        im = Image.blend(im, Image.new("RGB", im.size, "#fff4e6"), 0.14)
    return typepass(im, f)


if __name__ == "__main__":
    if "test" in sys.argv:
        Path("layout").mkdir(exist_ok=True)
        for f in map(int, sys.argv[2:]):
            compose(f, True).resize((960, 540), Image.Resampling.LANCZOS).save(
                f"layout/{f:04d}.png"
            )
    else:
        target = Path("Nothing-Loop-2.mp4")
        missing = [
            f for f in range(cuts[-1]) if not Path(f"frames/{f:04d}.png").is_file()
        ]
        if missing:
            raise FileNotFoundError(
                f"Render the missing frames first. First missing frame {missing[0]}"
            )
        proc = sp.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "1920x1080",
                "-framerate",
                "30",
                "-i",
                "-",
                "-i",
                "master.wav",
                "-vf",
                "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
                "-c:v",
                "libx264",
                "-threads",
                "8",
                "-preset",
                "slow",
                "-crf",
                "15",
                "-colorspace",
                "bt709",
                "-color_trc",
                "bt709",
                "-color_primaries",
                "bt709",
                "-movflags",
                "+faststart",
                "-c:a",
                "aac",
                "-b:a",
                "339k",
                "-ar",
                "48000",
                str(target),
            ],
            stdin=sp.PIPE,
        )
        for f in range(cuts[-1]):
            proc.stdin.write(compose(f).tobytes())
            if f % 15 == 0:
                print("encode", f, flush=True)
        proc.stdin.close()
        assert proc.wait() == 0
