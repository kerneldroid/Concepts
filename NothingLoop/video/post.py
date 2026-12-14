from titles import *
from shots import scene
import ctypes as c
from pathlib import Path

dll = c.CDLL("./build/diffusion.so")
finish = dll.finish
finish.argtypes = [c.c_void_p, c.c_int, c.c_float, c.c_float, c.c_float]
finish.restype = None


def project(n, pos):
    data = scene((n + 0.5) / 2)
    k, ox, oy, oz, h, dist, a, b, z, x, y, *rest = data[8:]
    a, b, z = map(radians, (a, b, z))
    right = np.array([cos(a), 0, -sin(a)])
    up = np.array([-sin(a) * sin(b), cos(b), -cos(a) * sin(b)])
    front = np.array([sin(a) * cos(b), sin(b), cos(a) * cos(b)])
    X = right * cos(z) - up * sin(z)
    Y = up * cos(z) + right * sin(z)
    p = np.array(pos) - np.array([ox, oy, oz])
    scl = dist / (dist - front @ p) / h
    return 960 + 1080 * (x + X @ p * scl), 540 - 1080 * (y + Y @ p * scl)


def glint(n):
    if n < 90:
        a = 1.09 + (n - 45) * 0.019
        return *project(
            n, (21.9 + 5.98 * cos(a), -63.7 + 5.98 * sin(a), 7.05)
        ), 0.71 * exp(-(((n - 45) / 10) ** 2))
    if n < 135:
        return *project(n, (-21.64, 62.41, 6.06)), 0.68 * exp(-(((n - 94) / 7) ** 2))
    if n < 180:
        return *project(n, (-2.58, 62.11, 6.06)), 0.57 * exp(-(((n - 142) / 7) ** 2))
    return 0, 0, 0


def process(n):
    src = bytearray(Path("build/frame.rgb").read_bytes())
    assert len(src) == 1920 * 1080 * 3
    finish(c.addressof(c.c_char.from_buffer(src)), n, *glint(n))
    if 600 <= n < 780 or n >= 963:
        im = Image.frombytes("RGB", (1920, 1080), bytes(src))
        return paint(im, n).tobytes()
    return src
