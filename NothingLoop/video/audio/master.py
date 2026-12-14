import numpy as np
from scipy.io.wavfile import read, write
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
from scipy.signal import sosfiltfilt, butter

r, y = read("mix.wav")
s = (y[:, 0] - y[:, 1]) / 2
s = sosfiltfilt(butter(2, 138, "highpass", fs=r, output="sos"), s) * 0.9
y = y.mean(1)[:, None] + np.stack([s, -s], axis=-1)
t = np.arange(len(y)) / r
y *= 10 ** (
    np.interp(
        t,
        [
            0,
            0.9,
            1.45,
            2.35,
            2.92,
            4.66,
            5.75,
            7.33,
            8.08,
            9.65,
            9.99,
            13.2,
            14.79,
            16.4,
            18,
        ],
        [0.5, 0.5, 0, 0.75, -0.2, 0, 1.1, 1.2, 0.2, 1, 0.1, -0.25, 0, 0, 0],
    )[:, None]
    / 20
)
y *= 10 ** (4.85 / 20)
pk = np.max(abs(y).reshape(-1, 48, 2), axis=(1, 2))
gr = np.minimum(1, 0.80 / np.maximum(maximum_filter1d(pk, 25), 1.0e-5))
g = gaussian_filter1d(gr, 3)
print("Gain reduction dB", 20 * np.log10(g.min()), "duty", np.mean(g < 0.99))
y *= np.interp(t * 1000, np.arange(len(g)), g)[:, None]
print("peak", abs(y).max(), "corr", np.corrcoef(y.T)[0, 1])
write("master.wav", r, y.astype("f"))
