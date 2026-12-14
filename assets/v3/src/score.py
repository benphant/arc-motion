import numpy as np
from scipy import signal
from scipy.io.wavfile import write

S = 48000
cuts = [
    0,
    32,
    58,
    84,
    95,
    101,
    107,
    120,
    135,
    148,
    162,
    177,
    190,
    204,
    219,
    227,
    237,
    245,
    256,
    268,
    276,
    286,
    294,
    302,
    313,
    320,
    326,
    334,
    342,
    349,
    357,
    363,
    370,
    377,
    384,
    390,
    395,
    400,
    502,
]


def score(m, ending=False):
    rng = np.random.default_rng(27 + m)
    out = np.zeros((round(S * 20.08), 2))

    def put(at, x, g, pan=0):
        i = round(S * at)
        x = x[: len(out) - i]
        out[i : i + len(x)] += g * x[:, None] * np.sqrt([1 - pan, 1 + pan])

    def time(d):
        return np.arange(round(S * d)) / S

    def noise(t, lo, hi):
        return signal.sosfilt(
            signal.butter(2, [lo, hi], fs=S, btype="bandpass", output="sos"),
            rng.normal(size=len(t)),
        )

    def note(at, n, d, g, k="lead", pan=0):
        t = time(d + 0.12)
        f = 440 * 2 ** ((n - 69) / 12)
        bend = (0.004 if m else 0.014) * np.sin(35 * t) * np.minimum(t * 6, 1) - (
            0.009 if m else 0.125
        ) * np.exp(-t / 0.043)
        if k != "lead":
            bend *= 0.1
        ph = np.cumsum(2 * np.pi * f / S * (1 + bend + noise(t, 1, 22) * 0.025))
        env = (1 - np.exp(-t / 0.014)) * np.exp(-np.maximum(t - d, 0) * 48)
        if k == "lead":
            if m:
                x = sum(
                    np.sin(ph * j + 0.2 * j) * a
                    for j, a in enumerate(
                        [0, 1, 0.43, 0.28, 0.17, 0.09, 0.12, 0.065, 0.023, 0.03]
                    )
                ) + 0.095 * noise(t, 1000, 6200)
                x += 0.39 * np.sin(ph * 1.501 + 0.02 * np.sin(33 * t))
            else:
                x = sum(
                    np.sin(ph * j + 0.33 * j * j)
                    * (
                        0.51
                        + 0.92 * np.exp(-(((j * f - 1200) / 510) ** 2))
                        + 1.04 * np.exp(-(((j * f - 3000) / 600) ** 2))
                    )
                    / j**1.13
                    for j in range(1, 19)
                )
                x += noise(t, 1700, 6400) * (0.075 + 0.38 * np.exp(-t * 42))
            x *= 0.65 + 0.35 * np.exp(-t * 9) + 0.05 * np.sin(t * 33)
        if k == "pluck":
            x = sum(
                np.sin(ph * j * (1 + 0.00006 * j * j))
                * np.exp(-t * (3 + j * 1.8))
                / j**0.88
                for j in range(1, 11)
            )
            env *= 1 + 3 * np.exp(-t * 90)
        if k == "pad":
            x = (
                sum(
                    np.sin(ph * r + q)
                    for q, r in enumerate([1, 0.996, 1.004, 2.002, 2.995])
                )
                * 0.32
            )
            env *= np.minimum(1, t / 0.36)
        put(at, x * env, g, pan)

    def hit(at, g, strong):
        t = time(0.52)
        if strong:
            put(
                at,
                (
                    np.sin(2 * np.pi * (53 * t - 2.1 * np.exp(-t * 41)))
                    + 0.35 * np.sin(2 * np.pi * 107 * t)
                )
                * np.exp(-10 * t)
                * np.minimum(1, 900 * t),
                g * 1.6,
            )
        for j in range(2):
            f = (670 if m else 1090) * (1 + 0.32 * j) * rng.uniform(0.91, 1.08)
            x = sum(
                np.sin(2 * np.pi * t * f * r) * np.exp(-t * dec)
                for r, dec in [(1, 64), (1.62, 102), (2.8, 130)]
            ) + 0.95 * noise(t, 2100, 9000) * np.exp(-145 * t)
            put(
                at + j * 0.011,
                x * np.minimum(1, t * 2500),
                g * (0.32 if j else (0.56 if m else 0.87)),
                (-0.32 if j else 0.23),
            )

    lead = [
        66,
        76,
        69,
        66,
        76,
        69,
        66,
        76,
        69,
        66,
        76,
        69,
        66,
        76,
        69,
        78,
        76,
        69,
        66,
        76,
        69,
        66,
        76,
        69,
        66,
        76,
        69,
        66,
        76,
        69,
        71,
        73,
        74,
        76,
        78,
        81,
        76,
        69,
    ]
    tr = -2 if m else 0
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        at = a / 25
        d = (b - a) / 25
        note(
            at,
            lead[i] + tr,
            min(0.48, 0.71 * d) if i != 37 else 0.24,
            0.25 if m else 0.29,
        )
        if i > 0:
            hit(
                at,
                0.14 + 0.135 * i / 37,
                i in [2, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 35, 37],
            )
        if not m and i in (3, 7, 10, 13, 16, 19, 22, 25, 28):
            for offset, amp in [(0.064, 0.31), (0.135, 0.51)]:
                hit(at + offset, amp, False)
        if m and i in (1, 6, 12, 15, 16, 24, 30):
            note(at, lead[i] + tr - 12, 0.31, 0.18, "lead", 0.32)
        if i >= 6 and i < 37:
            note(
                at,
                [54, 57, 61, 64, 69, 73, 76, 81][(i * 3) % 8] + tr,
                0.52,
                0.15,
                "pluck",
                (-1) ** i * 0.6,
            )
        if m and i % 3 == 0:
            note(at, 59 + tr, min(0.55, d), 0.095, "lead", -0.35)
    for start, end, ch in [
        (1.28, 4.28, [30, 42, 49, 57]),
        (4.28, 7.6, [30, 49, 57, 64]),
        (7.6, 10.24, [26, 45, 54, 61, 64]),
        (10.24, 12.52, [28, 47, 56, 62, 66]),
        (12.52, 14.28, [35, 47, 54, 57, 62]),
        (14.28, 16, [33, 52, 59, 62, 64]),
        (17.28, 19.83, [26, 45, 54, 61, 64]),
    ]:
        for j, n in enumerate(ch):
            note(
                start,
                n + tr,
                end - start,
                0.28 if j == 0 else 0.11,
                "pad",
                0.38 * (-1) ** j if j else 0,
            )
    for at, d in [(2.7, 1.58), (6.4, 1.2), (11, 1.52), (13.7, 2.3), (16.7, 0.58)]:
        t = time(d)
        put(at, noise(t, 500, 7200) * (t / d) ** 3, 0.13)
    for i, n in enumerate([69, 71, 73, 76]):
        note(16.74 + i * 0.127, n + tr, 0.06, 0.08, "pluck", i * 0.28 - 0.4)
    hit(17.28, 0.33, True)
    for a, n in [(17.28, 66), (18.12, 76), (18.48, 69), (18.84, 66), (19.25, 62)]:
        note(a, n + tr, 0.28, 0.24 if a < 18 else 0.13, "lead" if a < 18 else "pluck")
    for c in range(2):
        t = time(1.9)
        ir = noise(t, 170, 6600) * np.exp(-3.9 * t) * np.minimum(1, t * 32)
        ir /= np.linalg.norm(ir)
        out[:, c] += 0.37 * signal.fftconvolve(out[:, c], ir)[: len(out)]
    out[-24000:] *= np.linspace(1, 0, 24000)[:, None]
    out = np.tanh(out * 0.91) * (0.78 if m else 0.69)
    stem = ["北京", "融水"][m]
    if ending:
        out = out[round(S * cuts[-2] / 25):].copy()
        out[:480] *= np.linspace(0, 1, 480)[:, None]
        stem += "·片尾"
    write(stem + ".wav", S, (out * 32767).astype(np.int16))


if __name__ == "__main__":
    for m in range(2):
        score(m)
