"""Render a 16:9 still + inverse-depth pair as a local, silent Metal test shot."""

from pathlib import Path
import argparse, ctypes as ct, subprocess as sp, tempfile
import cv2 as cv
import numpy as np

profiles = {
    "plain": (0, 16),
    "metal": (0, 4),
    "silver": (1, 1),
    "foliage": (1, 4),
    "steam": (0, 18),
    "valley": (1, 2),
    "waterfall": (1, 3),
    "cloth": (1, 12),
    "river": (1, 30),
    "teacup": (0, 37),
    "village": (1, 37),
}


def run():
    p = argparse.ArgumentParser()
    p.add_argument("image")
    p.add_argument("depth")
    p.add_argument("output")
    p.add_argument("--ffmpeg", default="ffmpeg")
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--seconds", type=float, default=2.0)
    p.add_argument("--profile", choices=list(profiles), default="plain")
    p.add_argument("--slide", type=float, default=0.13)
    a = p.parse_args()
    if Path(a.output).exists():
        raise FileExistsError(a.output)
    w = a.width
    h = w * 9 // 16
    n = round(a.seconds * 50)
    if w < 320 or w % 32 or n < 2 or abs(a.slide) > 0.18:
        raise ValueError("Check size, slide, duration")
    im = cv.imread(a.image)
    z = cv.imread(a.depth, cv.IMREAD_UNCHANGED)
    if (
        im is None
        or z is None
        or z.ndim != 2
        or z.shape != im.shape[:2]
        or abs(im.shape[1] / im.shape[0] - 16 / 9) > 0.025
    ):
        raise ValueError("Use matched 16:9 image and grayscale depth")
    z = z.astype(np.float32)
    lo, hi = np.percentile(z, [0.8, 99.7])
    if hi <= lo:
        raise ValueError("Flat depth")
    z = cv.GaussianBlur(
        np.clip((z - lo) / (hi - lo), 0.0, 1.0).astype("float32"),
        (0, 0),
        max(2, im.shape[1] * 0.007),
    )
    im = cv.cvtColor(im, cv.COLOR_BGR2BGRA)
    root = Path(__file__).resolve().parents[1] / "assets/v3/src"
    m, i = profiles[a.profile]
    with tempfile.TemporaryDirectory() as d:
        obj = Path(d) / "render.dylib"
        sp.run(
            [
                "clang++",
                "-std=c++17",
                "-O3",
                "-fobjc-arc",
                "-framework",
                "Foundation",
                "-framework",
                "Metal",
                "-dynamiclib",
                str(root / "render.mm"),
                "-o",
                str(obj),
            ],
            check=True,
        )
        gpu = ct.CDLL(str(obj))
        gpu.setup.argtypes = [ct.c_char_p, ct.c_int, ct.c_int]
        gpu.plate.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int]
        gpu.frame.argtypes = [ct.c_void_p, ct.c_void_p]
        if gpu.setup((root / "lens.metal").read_bytes(), w, h) != 0:
            raise RuntimeError("Metal not ready")
        gpu.plate(im.ctypes.data, z.ctypes.data, im.shape[1], im.shape[0])
        b = np.empty((h, w, 4), np.uint8)
        enc = sp.Popen(
            [
                a.ffmpeg,
                "-n",
                "-v",
                "error",
                "-nostdin",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgra",
                "-s",
                f"{w}x{h}",
                "-r",
                "50",
                "-i",
                "-",
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-movflags",
                "+faststart",
                "-pix_fmt",
                "yuv420p",
                a.output,
            ],
            stdin=sp.PIPE,
        )
        try:
            for j in range(n):
                u = (j + 0.5) / n
                params = np.float32(
                    [
                        m,
                        i,
                        a.seconds * u,
                        u,
                        a.seconds,
                        1.0,
                        0.0,
                        0.5,
                        w,
                        h,
                        1.128,
                        0.014,
                        1.0,
                        0,
                        a.slide,
                        0,
                    ]
                )
                gpu.frame(params.ctypes.data, b.ctypes.data)
                if (b[:, :, 3] == 0).any():
                    raise RuntimeError("The mesh does not cover the entire render")
                enc.stdin.write(memoryview(b))
        finally:
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError("Encoding error")


if __name__ == "__main__":
    run()
