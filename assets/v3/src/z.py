import os, sys
from pathlib import Path
import cv2 as cv, numpy as np

root = Path(__file__).resolve().parent.parent
os.chdir(root)
sys.path.insert(0, str(root / "depth"))


def load():
    import torch
    from depth_anything_v2.dpt import DepthAnythingV2

    net = DepthAnythingV2(encoder="vits", features=64, out_channels=[48, 96, 192, 384])
    net.load_state_dict(torch.load("model.pth", map_location="cpu", weights_only=True))
    return net.eval().to("mps" if torch.backends.mps.is_available() else "cpu")


def where(m, i):
    key = "br"[m]
    if (m, i) in ((0, 3), (0, 8), (0, 9), (1, 8), (1, 2)):
        return f"{key}{i:02}", None
    if i == 16:
        return key.upper() + "14", 1
    if i in (0, 1, 15, 37):
        return f"{key}{i:02}", None
    k = i if i < 15 else i - 1
    return key.upper() + str((k // 2) * 2 + int(i > 15)), k % 2


def get(m, i):
    # An individual plate always overrides the original paired-plate layout.
    single = Path("plates", f"{m}_{i}.png")
    if single.is_file():
        return cv.imread(str(single))
    f, j = where(m, i)
    path = Path("plates", f + ".png")
    if not path.exists():
        return None
    p = cv.imread(str(path))
    if p is None:
        return None
    h, w = p.shape[:2]
    if j is None:
        return p
    cut = h // 2
    # Find the actual photographic join, allowing for slight offsets.
    a = np.abs(p[1:].astype(np.int16) - p[:-1]).mean((1, 2))
    cut += int(np.argmax(a[cut - 26 : cut + 26])) - 25
    return np.ascontiguousarray(p[j * cut + 3 : (cut - 3 if not j else h - 3)])


def depths():
    Path("z").mkdir(exist_ok=True)
    net = load()
    for i in range(38):
        for m in (0, 1):
            dst = Path("z", f"{m}_{i}.png")
            if dst.exists():
                continue
            im = get(m, i)
            if im is None:
                continue
            d = net.infer_image(im, 448 if im.shape[0] > 600 else 322)
            lo, hi = np.percentile(d, [0.8, 99.7])
            d = np.clip((d - lo) / (hi - lo), 0, 1)
            cv.imwrite(str(dst), (d * 65535).astype(np.uint16))
            print(dst, im.shape, flush=True)


if __name__ == "__main__":
    depths()
