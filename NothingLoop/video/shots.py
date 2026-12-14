from math import *


def sat(t):
    return max(0, min(1, t))


def sm(t):
    t = sat(t)
    return t * t * (3 - 2 * t)


def ease(t):
    return 1 - (1 - sat(t)) ** 3


def mix(a, b, t):
    return a + (b - a) * t


def expo(a, b, t):
    return a * (b / a) ** t


neutral = (251, 251, 252, 208, 210, 218)
dark = (46, 50, 58, 9, 10, 13)
white = (250, 249, 248, 218, 218, 221)
black = (17, 18, 20, 5, 6, 7)


def scene(f):
    P = []
    bg = neutral
    sh = 0

    def p(
        idx,
        h,
        yaw=0,
        tilt=0,
        roll=0,
        x=0,
        y=0,
        focus=(0, 0, 0),
        dist=None,
        tension=0,
        l=0,
        g=1,
        blur=0,
    ):
        P.append(
            (
                idx,
                *focus,
                h,
                dist or max(154, h * 3.15),
                yaw,
                tilt,
                roll,
                x,
                y,
                tension,
                l,
                g,
                blur,
            )
        )

    if f < 45:
        t = f / 45
        u = 0.7 * sm(t) + 0.3 * t
        bg = dark
        p(
            2,
            expo(6.7, 17.3, ease(t) * 0.72 + 0.28 * t),
            -33 * (1 - u),
            -39 * (1 - u),
            -64 + 64 * u,
            focus=(21.9, -63.7, 7.2),
            dist=108 + 54 * t,
            l=-1.26 + 2.28 * t,
            g=0.105 + 0.96 * sm(t * 3.2),
            blur=0.72,
        )
    elif f < 90:
        t = (f - 45) / 45
        v = 0.74 * sm(t) + 0.26 * t
        u = sm((t - 0.16) / 0.84)
        bg = white
        p(
            2 if f < 67.5 else 1,
            24.5 + 14 * v + 59 * t**7,
            -32 * v,
            20 * v,
            -28 * v,
            focus=(-20.6 + 12 * u, 61.25 - 9 * t**4, 6.2 - 1.4 * v),
            dist=172 + 145 * t**3,
            l=1 - 2.06 * t,
            g=1.07,
            blur=0.28 - 0.19 * t,
        )
    elif f < 150:
        t = (f - 90) / 60
        u = ease(t * 1.38)
        p(
            1,
            164 + 31 * u + 8 * t,
            -91 + 54 * u + 30 * t,
            -21 + 34 * u - 8 * t,
            26 - 45 * u + 16 * t,
            l=-0.6 + 1.25 * t,
            dist=610,
            g=1.08,
        )
    elif f < 180:
        t = (f - 150) / 30
        p(
            0,
            13 + 15 * t * t,
            27 + 26 * t,
            -38 + 31 * t,
            -46 - 36 * t,
            focus=(21.9, -11 - 20 * sm(t), 6.37),
            dist=135 + 61 * t,
            blur=0.55 - 0.31 * t,
            l=-0.7 + 1.54 * t,
        )
    elif f < 255:
        t = (f - 180) / 75
        tension = sm((t - 0.055) / 0.276) * (
            1 - sm((t - 0.68) / 0.161)
        ) + 0.054 * gaussian((t - 0.883) / 0.039)
        p(
            0,
            46 + 4 * sm(t),
            62 + 18 * sm(t * 1.42) - 27 * sm((t - 0.68) / 0.35),
            8 - 17 * t,
            -90 + 5 * cos(t * pi),
            focus=(21.9, -36.9, 7.6 + 4.6 * tension),
            dist=255,
            tension=tension,
            l=0.3 - t,
            g=1,
            blur=0.13,
        )
    elif f < 300:
        t = (f - 255) / 45
        for k in [1, 0, 2]:
            a = sm((t - 0.09 * abs(k - 1)) / 0.53)
            x = (1 - k) * (1.46 - 1.46 * a) + 0.13 - 0.28 * t
            p(
                k,
                43,
                -88.5 - 0.8 * t,
                -6 + 12 * t,
                90,
                x,
                (1 - k) * 0.306,
                focus=(-36, -1, 0),
                dist=850,
                l=0.84 - t * 1.43,
                g=1.26,
            )
    elif f < 390:
        k = int((f - 300) // 30)
        t = (f - 300 - k * 30) / 30
        u = 0.24 * ease((f - 300) / 90) + 0.76 * (f - 300) / 90
        bg = [white, (254, 247, 240, 225, 219, 216), dark][k]
        p(
            k,
            193 + 8 * u,
            (-35 + 39 * u),
            -9 + 12 * u,
            -7 + 7 * u,
            0.116 - 0.061 * u,
            -0.017,
            dist=740,
            l=-0.65 + 1.21 * u,
            g=1.07,
        )
        p(
            k,
            205 + 9 * u,
            214 - 43 * u,
            7 - 7 * u,
            -7 + 7 * u,
            0.48 + 0.024 * u,
            0.015,
            dist=740,
            l=0.65 - 1.39 * u,
        )
    elif f < 450:
        t = (f - 390) / 60
        u = 0.65 * sm(t) + 0.35 * ease(t)
        bg = black
        for k in [1, 2, 0]:
            idx = k - 1
            h = 70 + 139 * u
            p(
                k,
                h,
                154 + 26 * u,
                6 - 6 * u,
                -22 * (1 - u),
                idx * 76 / h,
                idx * (1 - u) * 0.24,
                dist=330 + 500 * u,
                l=0.85 - 1.45 * u,
            )
    else:
        t = (f - 450) / 90
        u = sm((t - 0.23) / 0.43)
        bg = tuple(mix(a, b, sm(t / 0.29)) for a, b in zip(black, neutral))
        for k in [1, 2, 0]:
            idx = k - 1
            r = sm((t - k * 0.059) / 0.243)
            p(
                k,
                209 + 36 * u,
                180 - 205 * r + 6 * t,
                6 * sin(r * pi),
                0,
                idx * (0.364 - 0.044 * u) - 0.321 * u,
                0,
                dist=840,
                l=-0.61 + 1.12 * t,
                g=1.06,
            )
    return (*bg, sh, len(P), *[v for q in P for v in q])


def gaussian(t):
    return exp(-t * t)
