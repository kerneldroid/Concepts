import json
import subprocess as sp
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from bank import events
from sequence import cuts

assert set(cuts[:-1]) <= set(events)
sr = 48000
N = 18 * sr
T = np.arange(N) / sr
tau = 2 * np.pi
rng = np.random.default_rng(3155)
D, B, H, F, W = [np.zeros((N, 2)) for _ in range(5)]


def filt(a, freq, kind="lowpass", order=2):
    return sosfilt(butter(order, freq, btype=kind, fs=sr, output="sos"), a, axis=0)


def unit(a):
    return a / (np.max(abs(a)) + 1e-10)


def time(d):
    return np.arange(int(sr * d)) / sr


def env(t, a=0.003, r=0.02):
    return (
        np.sin(1.570796 * np.minimum(1, t / a)) ** 2
        * np.sin(1.570796 * np.minimum(1, (t[-1] - t) / r)) ** 2
    )


def lay(bus, x, at, g=1, pan=0):
    j = round(at * sr)
    if x.ndim == 1:
        x = np.column_stack([x, x])
    pan = np.asarray(pan)
    pan = np.stack([np.sqrt(1 - pan), np.sqrt(1 + pan)], axis=-1)
    x = x * g * pan
    l = max(0, -j)
    r = min(len(x), N - j)
    if l < r:
        bus[j + l : j + r] += x[l:r]


bank = {}
for p in Path("sfx").glob("*.wav"):
    x, r = sf.read(p, always_2d=True)
    assert r == sr
    bank[p.stem] = unit(x)


def fx(
    key, at, g, pan=0, speed=1, dur=0.4, bus=F, peak=True, rev=False, high=75, low=16600
):
    x = bank[str(key)]
    if key == "whoosh_airy":
        low = 750
        g *= 0.28
    if key == "rise_reverse":
        low = 500
        g *= 0.12
    if rev:
        x = x[::-1]
    if speed != 1:
        x = resample_poly(x, 100, round(100 * speed), axis=0)
    x = filt(filt(x, high, "highpass"), low)
    shift = np.argmax(abs(x).max(1)) if peak else 0
    q = max(0, shift - int(sr * min(0.105, dur * 0.45)))
    x = unit(x[q : shift + int(sr * dur)])
    lay(
        bus,
        x * env(time(len(x) / sr + 1e-7), 0.00045, min(0.055, dur * 0.21))[:, None],
        at - (shift - q) / sr,
        g,
        pan,
    )


def hz(n):
    return 46.2493 * 2 ** (n / 12)


def sub(at, n, dur, g, glide=0):
    t = time(dur)

    q = tau * hz(n) * (t + glide * 0.032 * (1 - np.exp(-t / 0.032)))
    v = (
        np.sin(q)
        + 0.32 * np.sin(q * 2 + 0.45)
        + 0.16 * np.sin(q * 3 + 0.3)
        + 0.12 * np.sin(q * 5) * np.exp(-18 * t)
    )
    v = np.tanh(1.46 * v + 0.23 * np.exp(-10 * t) * np.sin(q * 7))
    lay(B, v * env(t, 0.006, 0.04) * np.exp(-0.72 * t / dur), at, g)


def stamp(at, n, g, dur=0.21, pan=0, metal=0.9):
    t = time(dur)
    p = tau * hz(n) * t

    index = (0.18 + 3.9 * np.exp(-t * 36)) * metal
    v = np.sin(p + index * np.sin(p * 2.005) + 2.5 * (1 - np.exp(-t * 190)))
    v += 0.32 * np.sin(1.5 * p + 0.7 * np.sin(3 * p)) * np.exp(-24 * t)
    v = filt(np.tanh(v * 1.26), 6300)
    lay(H, v * env(t, 0.0015, 0.018) * np.exp(-3.6 * t / dur), at, g, pan)


def wash(at, notes, dur, g, attack=0.18):
    t = time(dur)
    x = np.zeros((len(t), 2))
    for n in notes:
        for j in range(6):
            q = tau * hz(n) * (1 + (j - 2.5) * 0.0022) * t + rng.uniform(0, tau)
            v = np.sin(q + 0.32 * np.sin(q * 2 + t * 2)) + 0.15 * np.sin(3 * q)
            x += v[:, None] * np.array([j, 5 - j])
    x = filt(x, 170, "highpass")
    lay(W, unit(x) * env(t, attack, dur * 0.44)[:, None], at, g)


def air(at, dur, vol, pan=1, down=False):
    t = time(dur)
    a = t / dur
    u = 1 - a if down else a

    x = np.zeros((len(t), 2))
    for j, h in enumerate([170, 380, 840, 1700, 3500, 7100]):
        s = filt(rng.normal(size=(len(t), 2)), [h * 0.62, h * 1.52], "bandpass")
        x += s * np.exp(-14 * (u - 0.13 * j - 0.12) ** 2)[:, None] / np.sqrt(h)
    phase = np.cumsum(tau * hz(12) * (1 + 0.4983 * u**2) / sr)
    tone = np.sin(phase + 0.28 * np.sin(2 * phase)) + 0.23 * np.sin(phase * 3)
    texture = 0.04 * unit(filt(x, 470))
    gesture = texture + 0.34 * tone[:, None]
    lay(
        F,
        gesture * (np.sin(np.pi * a) ** 2)[:, None],
        at - dur * 0.53,
        vol,
        pan * (a * 0.84 - 0.42),
    )


wash(0, [19, 24, 26, 31], 2.03, 0.103, 0.52)
air(0.16, 0.55, 0.19, -1, True)
air(0.975, 0.42, 0.16, 1)
stamp(0.062, 24, 0.135, 0.39, -0.3)
stamp(0.74, 31, 0.09, 0.085, 0.3)
stamp(1.018, 19, 0.168, 0.34, 0.1)
stamp(1.5, 36, 0.11, 0.23, 0.28)
fx("riser_snatch", 1.87, 0.245, -0.08, 1.04, 0.12)
air(1.91, 0.36, 0.21, -1)

kicks = [
    (2, 1),
    (2.377, 0.58),
    (2.75, 0.87),
    (3, 1),
    (3.5, 0.92),
    (3.876, 0.46),
    (4, 1),
    (4.625, 0.9),
    (5, 1),
    (5 + 1 / 3, 0.70),
    (5 + 2 / 3, 0.68),
    (6, 0.95),
    (6.75, 0.65),
    (7.5, 0.78),
    (9, 0.84),
    (9.5, 0.59),
    (10.5, 1),
    (10.875, 0.61),
    (11, 0.91),
    (11.625, 0.79),
    (11.75, 0.45),
    (12, 1),
    (12.38, 0.69),
    (12.75, 0.85),
    (13, 1),
    (13.625, 0.95),
    (14, 1),
    (14.25, 0.62),
    (14.75, 0.93),
    (16, 1),
]
duck = np.ones(N)
for at, g in kicks:
    fx("kick_punch", at, 0.57 * g, 0, 1.09, 0.108, D, False, high=72)
    t = time(0.286)
    p = tau * (hz(0) * t + 2.55 * (1 - np.exp(-t / 0.020)))
    body = unit(np.sin(p) + 0.18 * np.sin(p * 2))
    e = bank["kick_electro"][: len(t)].mean(1)
    body = 0.89 * body + 0.11 * e
    lay(D, np.tanh(body * 1.45) * env(t, 0.001, 0.033) * np.exp(-10 * t), at, 0.61 * g)
    idx = round(sr * at)
    t = time(0.263)
    duck[idx : idx + len(t)] = np.minimum(
        duck[idx : idx + len(t)], 1 - 0.88 * g * np.exp(-((t / 0.106) ** 2))
    )

for start, notes in [
    (
        2,
        [
            (0, 0, 2),
            (3, 12, 1),
            (4, 0, 3),
            (7, 7, 1),
            (8, 0, 3),
            (11, 10, 1),
            (13, 7, 2),
        ],
    ),
    (4, [(0, 3, 3), (3, 15, 1), (5, 3, 2), (7, 7, 1)]),
    (6, [(0, -2, 3), (4, 10, 1), (6, -2, 2), (9, 5, 2), (12, 7, 3)]),
    (9, [(0, 0, 2), (4, -2, 2)]),
    (10.5, [(0, 0, 3), (3, 7, 1), (4, 12, 2), (7, 10, 1), (9, 0, 2)]),
    (
        12,
        [
            (0, 0, 3),
            (3, 12, 1),
            (5, 0, 2),
            (7, 7, 1),
            (8, 3, 3),
            (11, 15, 1),
            (13, 3, 2),
            (15, 5, 1),
        ],
    ),
    (14, [(0, 7, 2), (2, 7, 2), (5, 10, 1), (6, 12, 2)]),
]:
    for j, n, d in notes:
        sub(
            start + j * 0.125,
            n,
            d * 0.124,
            0.34 if n < 10 else 0.215,
            0.41 if d == 1 else 0.12,
        )
for j, n in enumerate([7, 5, 3]):
    sub(5 + j / 3, n, 0.265, 0.325, 0.23)
sub(16, 0, 1.44, 0.335, 0.28)

for at in [2.5, 3.5, 4.5, 6.5, 10.99, 11.5, 12.5, 13.5, 14.5]:
    fx("snare_tight", at, 0.295, 0.07, 1.03, 0.15, D)
    fx("clap_electro", at + 0.011, 0.151, -0.12, 0.92, 0.19, D)
for a, pattern in [
    (2, "..x.-.X..-x.x.X-"),
    (4, "X.X..-X-"),
    (6, "..x...-.x.X."),
    (10.5, "..x.X-x.-xx-"),
    (12, "X-x...X-x-X.-.X-"),
    (14, "-.X-xxXx"),
]:
    for j, mark in enumerate(pattern):
        if mark == ".":
            continue
        at = a + j * 0.125 + rng.uniform(-0.003, 0.003) + 0.009 * (j % 2)
        fx(
            "hat_pedal" if mark == "X" else "hat_closed",
            at,
            {"-": 0.039, "x": 0.08, "X": 0.102}[mark],
            rng.uniform(-0.43, 0.43),
            rng.uniform(0.93, 1.24),
            0.09 if mark == "X" else 0.048,
            D,
            high=3600,
        )
for j, at in enumerate(
    [
        2.1875,
        2.877,
        3.26,
        3.785,
        4.425,
        4.744,
        6.386,
        7.133,
        7.265,
        9.365,
        10.35,
        10.734,
        11.32,
        11.89,
        12.44,
        13.344,
        13.86,
        14.184,
        14.695,
    ]
):
    fx(
        ["rim_click", "tick_wood"][j % 2],
        at,
        0.078 + 0.021 * (j % 3),
        (-1) ** j * 0.35,
        1.2 - 0.12 * (j % 4),
        0.081,
        D,
    )

for start, seq in [
    (2, [(0, 24), (2, 36), (5, 31), (7, 27), (11, 19), (14, 26)]),
    (4, [(0, 27), (3, 39), (6, 34)]),
    (6, [(0, 22), (3, 34), (7, 29), (11, 24)]),
    (8, [(0, 36), (2, 43)]),
    (10.5, [(0, 24), (2, 36), (5, 31), (6, 27), (9, 19), (11, 22)]),
    (12, [(0, 24), (2, 36), (5, 31), (7, 27), (8, 27), (11, 39), (14, 34)]),
    (14, [(0, 31), (2, 43), (4, 36), (6, 34)]),
]:
    for j, n in seq:
        stamp(
            start + j * 0.125,
            n,
            0.125 if n < 34 else 0.077,
            0.19 if j else 0.32,
            0.22 * (-1) ** j,
        )
for j, n in enumerate([31, 29, 27]):
    stamp(5 + j / 3, n, 0.135, 0.24, (j - 1) * 0.38)
for x, notes, d, g in [
    (1.98, [12, 19, 27, 31], 2.095, 0.225),
    (4, [15, 22, 26, 31], 1.97, 0.20),
    (6, [10, 17, 26, 29], 1.96, 0.17),
    (7.94, [19, 26, 31, 36], 1.14, 0.089),
    (9, [12, 19, 24], 1.25, 0.096),
    (10.48, [12, 19, 27, 31], 2.57, 0.244),
    (13, [15, 22, 26, 31], 1.1, 0.219),
    (14, [19, 26, 31, 36], 1, 0.212),
    (16, [12, 19, 26, 27, 36], 1.97, 0.26),
]:
    wash(x, notes, d, g, 0.08)

for i, (f, key) in enumerate(sorted(events.items())):
    g = {
        0: 0.48,
        30: 0.43,
        45: 0.2,
        60: 0.26,
        180: 0.38,
        195: 0.34,
        225: 0.52,
        240: 0.123,
        270: 0.32,
        274: 0.28,
        285: 0.22,
        315: 0.63,
        330: 0.34,
        450: 0.17,
        480: 0.38,
        495: 0.096,
    }.get(f, 0.36)
    speed = {
        0: 0.76,
        30: 1.14,
        45: 0.65,
        180: 1.21,
        225: 0.82,
        240: 0.838,
        285: 1.33,
        315: 0.79,
        330: 1.49,
        495: 0.51,
    }.get(f, 1)
    fx(
        f,
        f / 30,
        g,
        0.16 * np.sin(i * 4.0),
        speed,
        0.165 if f not in [240, 480, 30] else 0.4,
        high=45,
        low=10500,
    )
for j, f in enumerate(
    [45, 60, 105, 120, 135, 150, 160, 170, 180, 240, 270, 330, 360, 390, 420, 450, 480]
):
    k = ["whoosh_stick", "whoosh_airy", "swipe_hand", "whoosh_plank"][j % 4]
    fx(
        k,
        f / 30 - 0.018,
        0.16 if f not in (160, 170, 240) else 0.08,
        0.29 * (-1) ** j,
        1.09 + 0.12 * (j % 5),
        0.185,
        rev=j % 2 == 0,
    )
for f in (60, 180, 315, 360, 480):
    fx("impact_metal", f / 30, 0.22 if f != 480 else 0.28, 0, 0.93, 0.84, high=65)
for j, f in enumerate([150, 170, 330, 450]):
    fx("glitch_data" if j % 2 else "glitch_chirp", f / 30, 0.092, -0.3, 1.19, 0.08)

air(7.03, 0.94, 0.19, 1)
air(9.33, 0.32, 0.182, -1, True)
air(10.12, 0.665, 0.22, 1)
for j in range(9):
    fx(
        "tick_wood",
        6.62 + 0.074 * j + 0.003 * j * j,
        0.044 + 0.008 * j,
        -0.29 + 0.065 * j,
        1.1 + 0.068 * j,
        0.029,
    )
for j in range(6):
    fx("160", 9.81 + 0.09 * j, 0.058 + 0.012 * j, 0.08, 1.45 - 0.097 * j, 0.025)
for at, sp1 in [(7.5, 0.86), (9.5, 1.2), (10.5, 0.69), (16.0, 0.96)]:
    fx("105", at, 0.38, 0, sp1, 0.12)
    stamp(at, 19, 0.142, 0.15, 0.06, 1.7)
fx("boom_wide", 15, 0.21, 0, 1.31, 0.45)
rise_time = time(0.55)
rise_phase = tau * hz(12) * (rise_time + 0.55 * rise_time**3)
rise = np.sin(rise_phase) + 0.14 * np.sin(2 * rise_phase)
lay(F, rise * (rise_time / 0.55) ** 2 * env(rise_time, 0.015, 0.058), 15.39, 0.073)
fx("rise_reverse", 15.91, 0.27, -0.09, 1.56, 0.035)
air(16.09, 0.48, 0.205, -1)
fx("boom_wide", 16, 0.25, 0, 1.03, 1.47)
stamp(16.075, 24, 0.18, 0.62, -0.22)
stamp(16.25, 31, 0.115, 0.38, 0.26)
stamp(16.5, 36, 0.094, 0.55, 0.15, 0.41)

for j, g in enumerate([0.226, 0.106, 0.045], 1):
    n = round(0.1875 * j * sr)
    W[n:] += filt(H[:-n, :: (-1 if j % 2 else 1)], [520, 6100], "bandpass") * g
for ch in range(2):
    t = time(0.23)
    ir = filt(rng.normal(size=len(t)), [410, 8200], "bandpass") * np.exp(-28 * t)
    ir[:465] = 0
    ir /= np.linalg.norm(ir)
    W[:, ch] += fftconvolve(0.16 * F[:, ch] + 0.116 * H[:, ch] + 0.055 * D[:, ch], ir)[
        :N
    ]
mix = D + (0.88 * B + 1.22 * W) * duck[:, None] + 1.25 * H + F * 0.94

mid = filt(mix, [250, 1960], "bandpass", 1)
mix += 0.47 * mid
side = filt((mix[:, 0] - mix[:, 1]) / 2, 230, "highpass")
mix += side[:, None] * np.array([0.19, -0.19])
mix -= 0.09 * filt(mix, 143)
mix = filt(filt(mix, 29, "highpass"), 17600)
mix *= env(T, 0.001, 0.29)[:, None]


def measure(x):
    sf.write("mix.wav", x, sr, subtype="FLOAT")
    txt = sp.run(
        [
            "ffmpeg",
            "-i",
            "mix.wav",
            "-af",
            "loudnorm=I=-13.5:TP=-1.6:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stderr
    d = json.loads(txt[txt.rindex("{") : txt.rindex("}") + 1])
    return float(d["input_i"]), float(d["input_tp"])


x = np.tanh(mix * 1.49)
for _ in range(3):
    lu, tp = measure(x)
    print("LUFS, true peak", lu, tp)
    x *= 10 ** ((-13.48 - lu) / 20)
    lim = maximum_filter1d(np.max(np.abs(x), axis=1), size=780)
    gain = np.minimum(1, 0.788 / (1e-8 + lim))
    x *= fftconvolve(
        np.pad(gain, 360, mode="edge"), np.hanning(721) / 360, mode="valid"
    )[:, None]
print("Master", measure(x))
sf.write("master.wav", x, sr, subtype="PCM_24")
