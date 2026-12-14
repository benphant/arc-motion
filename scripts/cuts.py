"""Estimate hard cuts in a constant-frame-rate reference. Review before reuse."""

import argparse
import cv2 as cv
import numpy as np
from pathlib import Path
import json

p = argparse.ArgumentParser()
p.add_argument("video")
p.add_argument("--floor", type=float, default=9.0)
p.add_argument("--ratio", type=float, default=2.2)
p.add_argument("--output", type=Path, required=True)
args = p.parse_args()
c = cv.VideoCapture(args.video)
fps = c.get(cv.CAP_PROP_FPS)
prev = None
diffs = [0.0]
while True:
    ok, im = c.read()
    if not ok:
        break
    sm = cv.resize(im, (160, 90), interpolation=cv.INTER_AREA)
    if prev is not None:
        diffs.append(float(np.mean(cv.absdiff(sm, prev))))
    prev = sm
c.release()
if prev is None or not fps:
    raise RuntimeError("Cannot decode the selected movie")
n = len(diffs)
peaks = []
for i, x in enumerate(diffs):
    if x < args.floor:
        continue
    base = np.median(diffs[max(0, i - 3) : i] + diffs[i + 1 : i + 4])
    if x > diffs[i - 1] and (i == n - 1 or x >= diffs[i + 1]) and x > args.ratio * base:
        peaks.append(i)
data = {
    "fps": fps,
    "source_frames": [0, *peaks, n],
    "seconds": [round(i / fps, 6) for i in [0, *peaks, n]],
    "at_25fps": [round(i * 25 / fps) for i in [0, *peaks, n]],
}
print(data["at_25fps"])
args.output.write_text(json.dumps(data, indent=2))
