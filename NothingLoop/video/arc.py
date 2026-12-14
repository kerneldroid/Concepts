import numpy as np
from PIL import Image
from pathlib import Path

names = ["Chalk", "Signal", "Ink"]
colors = [
    ["0a0606", "2d0903", "771300", "d12c04", "ff5207", "ff8336", "ffbc86", "ffe6c6"],
    ["08090c", "16171b", "36383c", "787976", "b3b2ac", "e6e1d6", "fbf7ee", "ffffff"],
    ["040509", "0d1017", "1a212e", "333d50", "5f6d85", "95a4b7", "d2dfed", "fbfcff"],
    ["040505", "0c0c0c", "1a1919", "2a2929", "424344", "747475", "ccc8bf", "fffaf2"],
]
colors = [np.array([list(bytes.fromhex(i)) for i in cs], "f") for cs in colors]


def generate(w, index):
    h = round(w * 20 / 9)
    rng = np.random.default_rng(438 + index)
    y, x = np.mgrid[0:h, 0:w].astype("float32") / w
    x -= 0.5
    y -= 1.11111
    img = np.zeros((h, w, 3), "float32")
    img[:] = [8, 9, 11]

    def arc(cx, cy, rotation, rx, ry, phase, hue, light=1, ribs=50):
        co = np.cos(rotation)
        si = np.sin(rotation)
        u = ((x - cx) * co + (y - cy) * si) / rx
        v = (-(x - cx) * si + (y - cy) * co) / ry
        a = np.arctan2(v, u)
        r = np.sqrt(u * u + v * v)
        d = 1 - r
        rim = np.exp(-np.abs(d) * 126)

        s = (
            2
            * np.pi
            * (ribs * r - 1.8 * np.sin(a * 2 - 0.7) * r + 1.6 * np.cos(r * 3.9 + a) * r)
        )
        t = phase + a + d * 3.65
        gradient = (0.5 + 0.5 * np.sin(t)) ** 1.25
        highlight = (0.5 + 0.5 * np.cos(t * 2 - 2.25)) ** 9
        body = (0.14 + 0.72 * gradient + 0.18 * highlight) * (
            0.24 + 0.76 * (np.sin(np.clip(r, 0, 1) * 1.98)) ** 1.5
        )
        mask = np.clip((r - 0.08) / 0.45, 0, 1)
        body = body * mask + 0.01 + 0.115 * np.exp(-np.abs(d) * 8)
        body += (
            mask
            * (
                0.023 * np.sin(s)
                + 0.047 * np.cos(s + 0.55)
                + 0.018 * np.cos(2 * s + 1.23)
            )
            * (0.36 + gradient)
        )
        body += rim * (0.20 + 0.25 * gradient)
        body *= light
        shade = np.where(d > 0, 1, 0.23 + 0.77 * (1 - np.exp(d.clip(-1, 0) * 9)))
        for k in range(3):
            c = np.interp(
                body, [0, 0.10, 0.25, 0.43, 0.65, 0.86, 1.08, 1.35], colors[hue][:, k]
            )
            img[:, :, k] = np.where(d >= 0, c, img[:, :, k] * shade)

    if index == 0:
        arc(0.23, -0.87, 0.6, 0.98, 0.86, 3.15, 1, 1.24, 36)
        arc(-0.25, -0.57, -0.56, 0.71, 0.82, 2.75, 0, 1.18, 45)
        arc(0.48, 0.72, -0.68, 0.82, 1.06, -0.05, 3, 1.20, 59)
        arc(0.52, 0.75, -0.68, 0.68, 0.90, 0.1, 1, 1.26, 45)
        arc(-0.70, 0.78, 0.14, 0.73, 0.97, -0.5, 0, 1.15, 40)
    if index == 1:
        arc(-0.14, -0.67, 0.2, 0.85, 0.84, 2.8, 0, 1.32, 44)
        arc(0.58, -0.83, -0.38, 0.56, 0.96, 2.9, 3, 1.40, 38)
        arc(0.21, 0.90, 0.33, 0.94, 0.99, 0.29, 0, 1.28, 55)
        arc(0.19, 0.91, 0.33, 0.62, 0.68, 0.46, 3, 1.22, 43)
        arc(-0.79, 0.75, -0.18, 0.72, 0.91, -0.4, 0, 1.17, 44)
    if index == 2:
        arc(0.02, -0.84, 0.3, 0.99, 1.25, 3.33, 3, 1.12, 49)
        arc(0.33, -0.50, 0.6, 0.82, 0.79, 3.68, 2, 1.07, 48)
        arc(-0.35, 0.74, -0.4, 0.69, 0.99, 0.54, 0, 1.32, 55)
        arc(-0.35, 0.74, -0.4, 0.645, 0.943, 0.54, 2, 1.05, 55)
        arc(0.84, 0.68, 0.40, 0.83, 1.08, 0.17, 3, 1.36, 51)
    img += rng.normal(0, 1.32, (h, w, 1))
    return Image.fromarray(np.uint8(np.clip(img, 0, 255)))


if __name__ == "__main__":
    for index, name in enumerate(names):
        (Path("build") / (name + ".raw")).write_bytes(generate(1620, index).tobytes())
