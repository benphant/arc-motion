"""1920x1080 logical coordinates, origin is the centre of the match arc."""

from math import *
from functools import lru_cache
from random import Random
from pathlib import Path
from contextlib import contextmanager
import ctypes as ct, numpy as np, skia as sk, subprocess, os
from PIL import ImageFont, ImageDraw, Image

ROOT = Path(__file__).resolve().parent
gold = "e8b763"
ivory = "fff0bd"
bronze = "9c582b"
ink = "101727"
red = "b82620"
jade = "0e6462"


@lru_cache(None)
def col(c):
    return int(("ff" if len(c) == 6 else "") + c, 16)


def fade(c, v):
    return "%02x" % max(0, min(255, int(v * 255))) + c[-6:]


def grad(x, y, X, Y, *cs):
    return sk.GradientShader.MakeLinear([(x, y), (X, Y)], [col(c) for c in cs])


def vert(y, Y, *cs):
    return grad(0, y, 0, Y, *cs)


def horiz(x, X, *cs):
    return grad(x, 0, X, 0, *cs)


def radial(x, y, r, *cs):
    return sk.GradientShader.MakeRadial((x, y), r, [col(c) for c in cs])


def paint(c, w=0):
    p = sk.Paint(AntiAlias=True)
    if type(c) == str:
        p.setColor(col(c))
    else:
        p.setShader(c)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def rect(x, y, w, h, c):
    C.drawRect(sk.Rect.MakeXYWH(x, y, w, h), paint(c))


def oval(x, y, w, h, c, s=0):
    C.drawOval(sk.Rect.MakeLTRB(x - w, y - h, x + w, y + h), paint(c, s))


def dot(x, y, r, c, s=0):
    C.drawCircle(x, y, r, paint(c, s))


def line(x, y, X, Y, c, w=1):
    C.drawLine(x, y, X, Y, paint(c, w))


def lines(ps, c, w=1):
    C.drawPoints(sk.Canvas.kLines_PointMode, ps, paint(c, w))


def path(ps, close=True):
    p = sk.Path()
    p.moveTo(*ps[0])
    for row in ps[1:]:
        if len(row) == 2:
            p.lineTo(*row)
        elif len(row) == 4:
            p.quadTo(*row)
        else:
            p.cubicTo(*row)
    if close:
        p.close()
    return p


def poly(ps, c, w=0, close=True):
    C.drawPath(path(ps, close), paint(c, w))


def curve(ps, c, w=1):
    poly(ps, c, w, False)


@contextmanager
def local(x=0, y=0, r=0, z=1, zy=None):
    C.save()
    C.translate(x, y)
    if r:
        C.rotate(r)
    C.scale(z, z if zy is None else zy)
    yield
    C.restore()


@contextmanager
def clip(ps):
    C.save()
    C.clipPath(path(ps) if type(ps) == list else ps, doAntiAlias=True)
    yield
    C.restore()


def arc(x, k=0.000152):
    return 8 + k * x * x


def band(y, h, c, k=0.000152):
    poly(
        [
            (-1100, arc(1100, k) + y),
            (0, arc(0, k) + y - k * 1100**2, 1100, arc(1100, k) + y),
            (1100, arc(1100, k) + y + h),
            (0, arc(0, k) + y + h - k * 1100**2, -1100, arc(1100, k) + y + h),
        ],
        c,
    )


def ray(x, y, r, c=ivory, v=0.65):
    dot(x, y, r, radial(x, y, r, fade(c, v), fade(c, v * 0.23), fade(c, 0)))


def sparkle(x, y, s, c=ivory):
    ray(x, y, s * 1.6, c, 0.52)
    with local(x, y, 18, s):
        poly(
            [
                (0, -1),
                (0.09, -0.1, 0.72, 0),
                (0.07, 0.08, 0, 1),
                (-0.07, 0.08, -0.72, 0),
                (-0.09, -0.1, 0, -1),
            ],
            c,
        )


def drift(u):
    return u * 0.65 + 0.35 * (1 - cos(pi * u)) * 0.5


def sky(top, mid, low, sun=None):
    rect(-980, -560, 1960, 1140, vert(-540, 250, top, mid, low))
    if sun:
        x, y, r = sun
        ray(x, y, 5 * r, "ffbe60", 0.45)
        ray(x, y, 1.65 * r, "ffdd89", 0.57)
        dot(x, y, r, vert(y - r, y + r, "fff7cf", "ffdd91"))
        for i in range(1, 6):
            dot(x, y, r * (1 + 0.14 * i), fade(ivory, 0.28 - i * 0.04), 0.8)


def clouds(u, n=10, c=ivory):
    R = Random(4)
    for i in range(n):
        x = (R.uniform(-1300, 1300) + u * (100 + 20 * i)) % 2600 - 1300
        y = R.uniform(-500, 125)
        with local(x, y, 0, R.uniform(0.4, 1.4)):
            a = R.uniform(0.05, 0.27)
            poly(
                [
                    (-340, 12),
                    (-235, 12, -192, 7, -131, 5),
                    (-70, -1, -82, 12, -47, -4),
                    (-17, -19, 5, -10, 29, -11),
                    (51, -11, 72, -5, 95, -4),
                    (112, -3, 100, 4, 142, 6),
                    (204, 8, 240, 12, 300, 12),
                ],
                fade(c, a),
            )
            line(-280, 18, 100, 18, fade(c, a * 0.85), 1)
            line(50, 22, 184, 22, fade(c, a), 1.4)


def flock(u, x0=-900, y=-250, dx=1100, n=7, sz=1, c=ink):
    for i in range(n):
        x = x0 + dx * u - 55 * i
        h = y + 30 * sin(4 * u + 0.5 * i) + 19 * i * (-1) ** i - 70 * u
        f = sin(13 * u + 1.89 * i) * 13
        with local(x, h, -7 + sin(5 * u + i) * 9, sz * (1 - i * 0.065)):
            poly(
                [
                    (-17, -f),
                    (-11, -5 - f * 0.47, -5, -5, 0, -2),
                    (2, -3, 6, -3, 9, -2),
                    (4, -2, 6, 1, 1, 2),
                    (-2, 2, -7, 6, -13, 6),
                    (-8, 3, -5, 1),
                    (-8, -1, -13, -f * 0.52, -17, -f),
                ],
                c,
            )
            poly(
                [
                    (-3, 0),
                    (4, -5, 12, -6 - f * 0.35, 18, -f),
                    (9, -3 - f * 0.18, 8, 0, 0, 2),
                ],
                c,
            )


def specks(u, n=46, c=ivory, seed=91, speed=160):
    R = Random(seed)
    for i in range(n):
        x = R.uniform(-990, 990) + sin(i + u * 4) * 34
        y = 580 - (R.random() * 1160 + speed * u * (0.35 + R.random())) % 1160
        a = 0.5 + 0.45 * sin(i * 53 + u * 6)
        s = R.uniform(0.6, 2.5)
        dot(x, y, s, fade(c, a))
        if s > 1.9:
            ray(x, y, s * 5, c, a * 0.52)


def studio(u, pal):
    a, b, c = pal
    sky(a, b, c)
    ray(-530 + u * 1020, 100, 800, c, 0.32)
    specks(u, 50)


def init(w):
    global C, surface, buf, S, gpu
    S = w / 1920
    buf = np.empty((w * 9 // 16, w, 4), np.uint8)
    surface = sk.Surface.MakeRasterDirect(
        sk.ImageInfo.Make(
            w * 1,
            w * 9 // 16,
            sk.ColorType.kBGRA_8888_ColorType,
            sk.AlphaType.kOpaque_AlphaType,
        ),
        buf,
    )
    C = surface.getCanvas()
    C.scale(S, S)
    C.translate(960, 540)
    gpu = ct.CDLL(str(ROOT / "glaze.dylib"))
    gpu.initialize.argtypes = [ct.c_char_p]
    assert gpu.initialize((ROOT / "glaze.metal").read_bytes()) == 0
    gpu.filterFrame.argtypes = [
        ct.c_void_p,
        ct.c_int,
        ct.c_int,
        ct.c_float,
        ct.c_float,
        ct.c_float,
    ]


def finish(t, u, m):
    surface.flushAndSubmit()
    gpu.filterFrame(buf.ctypes.data, buf.shape[1], buf.shape[0], t, u, m)
    return buf


@lru_cache(128)
def labelmask(txt, size, gap):
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Songti.ttc", size, 1)
    a = Image.new("L", ((size + gap) * len(txt) + size, size * 2))
    d = ImageDraw.Draw(a)
    for j, s in enumerate(txt):
        d.text((size // 2 + (gap + size) * j, 0), s, font=font, fill=255)
    return np.array(a.crop(a.getbbox()))[:, :, None] / np.float32(255)


def caption(txt, dark=False, end=False, opacity=1, y=-108):
    if opacity <= 0:
        return
    a = labelmask(txt, round((86 if end else 54) * S), round((15 if end else 6) * S))
    h, w, _ = a.shape
    x0 = (buf.shape[1] - w) // 2
    y0 = round((540 + y) * S) - h // 2
    dst = buf[y0 : y0 + h, x0 : x0 + w, :3]
    alpha = a * opacity
    dst[:] = (
        dst * (1 - alpha)
        + np.float32([26, 22, 33] if dark else [205, 238, 255]) * alpha
    )
