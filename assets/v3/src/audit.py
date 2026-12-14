"""Diagnostic, not a semantic judge. Match actual visual cuts and estimate non-global motion."""

import argparse, cv2 as cv, numpy as np, json, sys
from pathlib import Path
from film import cuts, labels


def sequence(m):
    return [(n,) for n in labels[m]]


cv.setNumThreads(2)
cv.setRNGSeed(42)


def compare(a, b):
    # Track across a short interval. Remove a single global similarity (including pans and zooms).
    p = cv.goodFeaturesToTrack(a, 500, 0.012, 6, blockSize=5)
    mat = None
    valid = 0
    if p is not None and len(p) > 10:
        q, s, _ = cv.calcOpticalFlowPyrLK(a, b, p, None, winSize=(19, 19), maxLevel=3)
        back, st, _ = cv.calcOpticalFlowPyrLK(
            b, a, q, None, winSize=(19, 19), maxLevel=3
        )
        ok = (
            (s.ravel() != 0)
            & (st.ravel() != 0)
            & (np.linalg.norm((p - back).reshape(-1, 2), axis=1) < 1.2)
        )
        valid = int(ok.sum())
        if valid >= 9:
            mat, _ = cv.estimateAffinePartial2D(q[ok], p[ok], ransacReprojThreshold=1.6)
    h, w = a.shape
    d = cv.absdiff(a, b)
    if mat is not None:
        r = cv.warpAffine(b, mat, (w, h), borderMode=cv.BORDER_REFLECT)
        d = np.minimum(cv.absdiff(a, r), d)
    return round(100 * float(np.mean(d[6:-6, 10:-10] > 12)), 2), valid


def run(movie, m, ending=False):
    seq = sequence(m)[-1:] if ending else sequence(m)
    timeline = [0, cuts[-1]-cuts[-2]] if ending else cuts
    cap = cv.VideoCapture(str(movie))
    fps = cap.get(cv.CAP_PROP_FPS)
    if not cap.isOpened():
        raise RuntimeError(movie)
    boundaries = [round(i * fps / 25) for i in timeline]
    shape = [int(cap.get(k)) for k in [3, 4]]
    oldsm = None
    changes = []
    i = 0
    j = 0
    rows = []
    smalls = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if j >= len(seq):
            raise ValueError("Unexpected tail frames")
        a = cv.cvtColor(
            cv.resize(f, (640, 360), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY
        )
        sm = cv.resize(a, (160, 90), interpolation=cv.INTER_AREA)
        if oldsm is not None:
            changes.append(round(cv.norm(sm, oldsm, cv.NORM_L1) / sm.size, 3))
        oldsm = sm
        # Measure only the foreground below the arc, excluding titles.
        smalls.append(cv.GaussianBlur(a[185:350, 10:-10], (3, 3), 0.65))
        if i == (boundaries[j] + boundaries[j + 1]) // 2:
            roi = cv.cvtColor(
                cv.resize(f, (1920, 1080), interpolation=cv.INTER_AREA)[
                    574:1010, 80:1840
                ],
                cv.COLOR_BGR2GRAY,
            )
            grad = np.maximum(
                abs(cv.Sobel(roi, cv.CV_32F, 1, 0)), abs(cv.Sobel(roi, cv.CV_32F, 0, 1))
            )
            sharp = round(float(np.percentile(grad, 99)), 2)
        i += 1
        if i == boundaries[j + 1]:
            n = len(smalls)
            gap = min(max(1, n // 5), max(1, round(fps * 0.11)))
            indexes = np.unique(np.linspace(0, n - gap - 1, min(8, n - gap), dtype=int))
            stats = [compare(smalls[k], smalls[k + gap]) for k in indexes]
            vals, track = map(list, zip(*stats))
            rows.append(
                dict(
                    scene=j + 1,
                    label=seq[j][0],
                    start=boundaries[j],
                    end=i,
                    local_change_pct=round(float(np.median(vals)), 2),
                    matches=int(np.median(track)),
                    edge_p99_1080=sharp,
                )
            )
            j += 1
            smalls = []
    cap.release()
    peaks = set(int(k) + 1 for k in np.argsort(changes)[1-len(seq):]) if len(seq) > 1 else set()
    misses = sorted(set(boundaries[1:-1]) - peaks)
    result = dict(
        file=str(movie),
        size=shape,
        fps=fps,
        frames=i,
        expected_frames=boundaries[-1],
        missed_cuts=misses,
        duplicate_transitions=[k + 1 for k, d in enumerate(changes) if d < 0.05],
        shots=rows,
    )
    print(
        str(movie),
        shape,
        fps,
        i,
        misses,
        "Median residual (%) / edge P99",
        np.median([r["local_change_pct"] for r in rows]),
        np.median([r["edge_p99_1080"] for r in rows]),
        "Inspect:",
        [
            (r["label"], r["local_change_pct"])
            for r in rows
            if r["local_change_pct"] < 2
        ],
    )
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("movie", type=Path)
    ap.add_argument("--edition", type=int, default=0)
    ap.add_argument("--ending", action="store_true")
    ap.add_argument("--json", type=Path, required=True)
    args = ap.parse_args()
    report = run(args.movie, args.edition, args.ending)
    args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    if report["frames"] != report["expected_frames"]:
        sys.exit("Wrong frame count")
