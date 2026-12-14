import numpy as np
from scipy.io.wavfile import read, write
from scipy.signal import sosfilt, butter, fftconvolve
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
from functools import lru_cache
from numpy import pi, sin, cos, exp
import warnings

warnings.filterwarnings("ignore")
R = 48000
n = R * 18
bus = np.zeros((n, 2))
send = np.zeros_like(bus)
delay = np.zeros_like(bus)
rand = np.random.default_rng(2112)


def filt(x, f, kind="lowpass", order=2, r=R):
    return sosfilt(butter(order, f, kind, fs=r, output="sos"), x, axis=0)


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def times(d):
    return np.arange(round(R * d)) / R


def norm(y):
    y = y[: len(y) // 480 * 480]
    return np.sqrt(np.max(np.mean(y.reshape(-1, 480, 2) ** 2, axis=(1, 2))))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def add(st, y, g, pan=0, room=0.24, echo=0):
    if y.ndim == 1:
        y = np.column_stack([y, y])
    if len(y) < 500:
        return
    y = y / (norm(y) + 1e-10) * g
    y *= np.column_stack((np.sqrt(1 - np.asarray(pan)), np.sqrt(1 + np.asarray(pan))))
    a = round(st * R)
    i = max(0, -a)
    j = min(n - a, len(y))
    if j <= i:
        return
    sub = slice(a + i, a + j)
    bus[sub] += y[i:j]
    send[sub] += y[i:j] * room
    delay[sub] += y[i:j] * echo


@lru_cache(None)
def wav(name):
    r, a = read(name + ".wav")
    a = a.astype("d")
    if a.ndim == 1:
        a = np.column_stack((a, a))
    a = filt(a, 36 if name != "sha" else 1400, "highpass", r=r)
    aa = np.max(abs(a), axis=1)
    s = max(0, np.where(aa > 0.046 * max(aa))[0][0] - int(0.003 * r))
    return a[s:], r


def load(name, rate, d):
    a, r = wav(name)
    t = times(min(d, (len(a) - 3) / r / rate))
    p = t * r * rate
    ii = p.astype(int)
    f = (p - ii)[:, None]
    return t, a[ii] + f * (a[ii + 1] - a[ii])


pitch = {
    "p": {
        "C2": 35.94,
        "G2": 42.94,
        "C3": 47.97,
        "G3": 54.96,
        "C4": 59.96,
        "G4": 67,
        "C5": 71.98,
        "G5": 78.98,
    },
    "h": {"A2": 44.92, "E3": 51.94, "D4": 61.87, "C5": 71.89},
    "m": {"G2": 55, "F3": 65, "C4": 72.04, "G4": 78.98},
    "b": {"C1": 36.04, "E1": 39.91, "G1": 42.96, "D2": 49.96, "A2": 57.02},
}


def note(kind, st, k, g, d, pan=0, room=0.22, echo=0, rev=False, soft=1):
    pp = pitch[kind]
    key = min(pp, key=lambda q: abs(pp[q] - k))
    t, a = load(kind + key, 2 ** ((k - pp[key]) / 12), d)
    y = a * 0.65 + a.mean(axis=1, keepdims=True) * 0.35
    cutoff = {"p": 3650, "h": 4200, "m": 2670, "b": 1460}[kind] * soft
    y = filt(y, cutoff)
    fade = min(d * 0.4, {"p": 0.43, "h": 0.46, "m": 0.18, "b": 0.24}[kind])
    env = smooth(t / 0.002) * smooth((t[-1] - t) / fade)
    if kind == "p":
        env *= exp(-t * 0.49)
    y *= env[:, None]
    if rev:
        y = (
            y[::-1]
            * smooth(t / (d * 0.84))[:, None]
            * smooth((t[-1] - t) / 0.074)[:, None]
        )
        y = filt(y, 1700)
    add(st, y, g, pan, room, echo)


def chord(st, notes, d, g, roll=0.018):
    for j, k in enumerate(notes):
        note(
            "p",
            st + roll * j + rand.uniform(-0.004, 0.005),
            k,
            g * [1, 0.69, 0.65, 0.78, 0.55][j],
            d - j * roll,
            (j - 1.5) * 0.103,
            0.31,
            0.038,
        )


def sub(st, k, d, g):
    t = times(d)
    p = 2 * pi * hz(k) * (t + 0.0008 * (1 - exp(-30 * t)))
    y = (
        (sin(p) + 0.22 * sin(2 * p) + 0.082 * sin(3 * p))
        * smooth(t / 0.052)
        * smooth((d - t) / (0.38 * d))
        * exp(-1.29 * t / d)
    )
    add(st, y, g, 0, 0)


def bass(st, k, d, g=1):
    note("b", st, k + 12, 0.133 * g, d, -0.065, 0.125, 0, soft=1.18)
    sub(st + 0.006, k, d, 0.136 * g)


def drum(name, st, g, rate=1, pan=0, d=0.4, room=0.14, lo=5800):
    t, y = load(name, rate, d)
    y = filt(y, lo)
    y *= (smooth(t / 0.001) * smooth((t[-1] - t) / min(0.095, d * 0.38)))[:, None]
    add(st, y, g, pan, room)


def thud(st, g=1):
    drum("hand", st, 0.166 * g, 0.89, 0, 0.33, 0.1, 1750)
    t = times(0.29)
    a = (
        sin(2 * pi * (54 * t + 1.48 * (1 - exp(-55 * t))))
        * smooth(t / 0.002)
        * exp(-t * 15)
    )
    add(st, a, 0.128 * g, 0, 0)


def air(st, d, g, pan=0.4, bright=1):
    t = times(d)
    x = rand.normal(size=len(t))
    y = filt(x, [230, 2000 * bright], "bandpass")
    z = filt(x, [1200 * bright, 3800 * bright], "bandpass")
    y = y / np.std(y) + 0.42 * t / d * z / np.std(z)
    add(st, y * sin(pi * t / d) ** 2.6, g, pan * (t / d * 2 - 1), 0.34)


def cloth(st, d, g, pan=0.23):
    t = times(d)
    v = t / d
    x = filt(rand.normal(size=len(t)), [560, 4900], "bandpass")
    mod = np.interp(
        t, np.linspace(0, d, round(d * 112)), rand.uniform(0.12, 1, round(d * 112))
    )
    y = x * sin(pi * v) ** 1.35 * mod * (1 + 0.12 * sin(2 * pi * (28 * t + 49 * t * t)))
    add(st, y, g, pan * (2 * v - 1), 0.12)


def touch(st, g, pan=0):
    drum("wood", st, 0.048 * g, 0.67, pan, 0.092, 0.14, 3600)
    drum("tap", st + 0.016, 0.081 * g, 1.15, -pan * 0.2, 0.143, 0.09, 2300)


def halo(st, d, keys, g):
    for j, k in enumerate(keys):
        t = times(d)
        ph0 = rand.random() * 2 * pi
        f = hz(k)
        tones = []
        for c in (-1, 1):
            p = 2 * pi * f * (t * (1 + c * 0.0015) + 0.00019 * sin(4.2 * t + ph0))
            tones.append(sin(p + ph0) + 0.19 * sin(2 * p + ph0) + 0.095 * sin(3 * p))
        y = np.stack(tones, 1) * (sin(pi * t / d) ** 1.55)[:, None]
        add(st, y, g * (1 - 0.10 * j), 0, 0.49)


note("p", 0.018, 57, 0.105, 1.41, -0.15, 0.48, 0.13)
note("m", 0.04, 64, 0.087, 1, 0.18, 0.41, 0.12)
sub(0.018, 33, 1.24, 0.08)
air(0.01, 0.81, 0.038, -0.74, 0.62)
drum("sl", 0.025, 0.047, 0.98, -0.18, 0.124)
note("h", 0.588, 71, 0.062, 0.81, 0.27, 0.42, 0.16)
note("h", 0.65, 76, 0.062, 0.856, -0.32, 0.49, 0, True)
halo(0.39, 2.49, [57, 61, 64], 0.018)
touch(1.48, 0.87, 0.18)
chord(1.5, [50, 57, 61, 66], 1.41, 0.085, 0.024)
note("m", 1.51, 69, 0.093, 0.77, -0.08, 0.35, 0.13)
bass(1.49, 38, 0.91, 0.69)
note("p", 1.976, 64, 0.052, 0.68, 0.17, 0.27, 0.09)
note("h", 2.249, 61, 0.092, 0.88, -0.25, 0.3, 0.04)
drum("slit", 2.243, 0.059, 1.1, -0.31, 0.18)
air(2.42, 0.72, 0.066, 0.72, 0.84)
note("p", 2.465, 69, 0.066, 0.55, 0.26, 0.36, 0, True)

thud(3, 0.99)
bass(3.015, 30, 1.03, 1)
chord(3.01, [52, 57, 61, 68], 1.77, 0.086)
halo(2.88, 2.3, [52, 61, 68], 0.026)
note("p", 3.37, 73, 0.09, 1.25, 0.17, 0.36, 0.11)
note("m", 3.737, 69, 0.074, 0.62, -0.32, 0.27, 0.06)
drum("sn", 3.747, 0.069, 0.81, 0.06, 0.17, 0.19, 3900)
drum("sha", 3.542, 0.03, 0.87, -0.29, 0.16, 0.2, 6440)
drum("sha", 3.923, 0.021, 1, 0.35, 0.15, 0.18, 7250)
thud(4.128, 0.65)
bass(4.13, 33, 0.74, 0.79)
note("h", 4.15, 64, 0.074, 0.65, -0.09, 0.21)
note("p", 4.515, 61, 0.067, 0.66, 0.24, 0.29)
drum("tap", 4.687, 0.054, 1.04, 0.24, 0.19)

cloth(4.94, 0.92, 0.036, -0.48)
note("p", 5.016, 54, 0.081, 1.44, -0.16, 0.34)
note("p", 5.047, 61, 0.066, 1.61, 0.09, 0.42)
note("h", 5.41, 64, 0.051, 1.23, 0.28, 0.45, 0.12)
note("h", 5.78, 69, 0.041, 0.95, -0.22, 0.44)
air(5.7, 0.51, 0.027, -0.46, 0.58)
cloth(6.11, 0.68, 0.034, 0.39)
note("h", 6.132, 76, 0.057, 0.723, 0.24, 0.47, 0, True)
halo(5.88, 2.18, [57, 64, 71], 0.035)
note("p", 6.83, 71, 0.086, 1.12, 0.16, 0.58, 0.074)
note("h", 7.185, 69, 0.052, 0.71, -0.32, 0.51)
cloth(7.738, 0.342, 0.045, -0.26)
touch(8.052, 1.26, -0.09)
drum("bass", 8.075, 0.085, 0.82, 0.02, 0.31, 0.16, 980)

air(8.364, 0.626, 0.049, 0.86, 1.23)
note("b", 8.482, 45, 0.122, 0.66, -0.24, 0.22)
drum("sl", 8.5, 0.074, 0.84, -0.18, 0.176)
note("m", 8.706, 57, 0.068, 0.46, 0.26, 0.21)
note("m", 9.012, 61, 0.086, 0.58, -0.19, 0.24)
drum("tap", 9.002, 0.059, 0.92, 0.12, 0.246)
note("m", 9.362, 64, 0.079, 0.44, 0.18, 0.32)
note("h", 9.42, 69, 0.056, 0.6, 0.28, 0.41, 0, True)
drum("sha", 9.724, 0.027, 0.81, 0.12, 0.162)

thud(9.995, 0.91)
bass(10, 38, 0.92, 0.94)
chord(10.003, [50, 57, 61, 64], 1.04, 0.088, 0.014)
note("h", 10.034, 69, 0.089, 0.98, 0.22, 0.28, 0.05)
note("p", 10.626, 73, 0.067, 0.87, 0.12, 0.29, 0.05)
drum("sha", 10.373, 0.032, 0.86, -0.22, 0.14)
drum("tap", 10.74, 0.069, 0.95, 0.1, 0.156)
drum("hand", 10.993, 0.153, 1.19, 0, 0.28, 0.13, 2600)
bass(11.014, 33, 0.865, 0.94)
chord(11, [52, 57, 61, 66], 1.18, 0.087, 0.009)
note("m", 11.01, 76, 0.083, 0.67, -0.23, 0.28, 0.12)
drum("sn", 11.486, 0.072, 0.84, 0.05, 0.16, 0.31, 3700)
note("h", 11.488, 73, 0.088, 0.73, 0.16, 0.3)
drum("sha", 11.575, 0.023, 1, -0.33, 0.14)
note("b", 11.737, 52, 0.076, 0.38, -0.14, 0.18)
thud(11.997, 0.82)
bass(12, 35, 0.944, 0.95)
chord(12, [54, 57, 62, 66], 1.03, 0.076, 0.026)
note("p", 12.022, 69, 0.088, 0.85, 0.23, 0.28)
note("p", 12.398, 66, 0.079, 0.59, -0.21, 0.27)
note("h", 12.666, 62, 0.071, 0.52, 0.18, 0.25)
air(12.551, 0.639, 0.05, -0.7, 1.11)

halo(12.46, 3.67, [52, 59, 64, 66], 0.038)
thud(13, 0.92)
bass(13.01, 28, 1.49, 0.96)
chord(13.018, [52, 59, 64, 69], 1.77, 0.085, 0.044)
note("h", 13.401, 71, 0.071, 1.316, 0.32, 0.36, 0.06)
note("h", 13.925, 76, 0.064, 1.111, -0.23, 0.38, 0.08)
note("p", 14.375, 68, 0.084, 1.15, 0.09, 0.34)
note("p", 14.397, 59, 0.082, 1.33, -0.11, 0.31)
drum("bass", 14.478, 0.101, 1.1, 0, 0.51, 0.24, 1000)
air(14.92, 0.674, 0.068, 0.78, 0.76)
for i, k in enumerate([64, 68, 71]):
    note("m", 15.27 + i * 0.184, k, 0.061 + i * 0.004, 0.48, -0.31 + i * 0.31, 0.31)
    drum(
        "sha",
        15.232 + i * 0.189,
        0.016,
        0.69 + 0.1 * i,
        -0.39 + i * 0.39,
        0.128,
        0.17,
        4900,
    )
note("p", 15.754, 76, 0.066, 0.782, 0.18, 0.5, 0, True)
air(15.83, 0.731, 0.032, -0.67, 0.51)

bass(16.479, 33, 1.332, 0.8)
chord(16.498, [45, 52, 59, 61], 1.477, 0.083, 0.021)
note("p", 16.554, 69, 0.111, 1.44, 0.07, 0.42)
note("h", 16.654, 76, 0.055, 1.321, 0.19, 0.39)
drum("sl", 16.505, 0.042, 1.3, -0.1, 0.134, 0.18)

for i in [1, 2]:
    j = int(R * 0.371 * i)
    bus[j:] += filt(delay[:-j, ::-1], [215, 3500], "bandpass") * (
        0.68 if i == 1 else 0.22
    )
for ch in range(2):
    t = times(1.95)
    ir = rand.normal(0, 1, len(t)) * exp(-t * 4.95) * smooth((t - 0.011) / 0.037)
    ir = filt(ir, [132, 6100], "bandpass")
    ir /= np.linalg.norm(ir)
    for dt, a in [
        (0.017, 0.31),
        (0.027, -0.22),
        (0.044, 0.19),
        (0.069, 0.15),
        (0.101, -0.13),
    ]:
        ir[int(R * (dt + rand.random() * 0.007))] += a
    bus[:, ch] += (
        0.73 * fftconvolve(send[:, ch] * 0.77 + send[:, 1 - ch] * 0.23, ir)[:n]
    )
bus = filt(bus, 33, "highpass")
bus *= smooth((np.arange(n)[::-1] / R) / 0.428)[:, None]
bus *= smooth((np.arange(n) / R) / 0.017)[:, None]
write("mix.wav", R, bus.astype("f"))
