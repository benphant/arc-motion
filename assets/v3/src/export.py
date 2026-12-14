"""Render the supplied final shots, or the original full V3 edit with local plates."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import wave
import numpy as np
from film import cuts, labels, init, setshot, draw
from z import where
from audit import run
from score import score


def render(m, ffmpeg, ending, w=1920):
    indices = range(len(cuts) - 2 if ending else 0, len(cuts) - 1)
    name = ["北京", "融水苗族自治县"][m]
    dest = Path(name + ("·片尾" if ending else "·写实版") + ".mp4")
    tmp = dest.with_suffix(".partial.mp4")
    missing = []
    for i in indices:
        alt = Path("plates", where(m, i)[0] + ".png")
        plate = Path("plates", f"{m}_{i}.png")
        depth = Path("z", f"{m}_{i}.png")
        if not (plate.is_file() or alt.is_file()):
            missing.append(str(plate))
        if not depth.is_file():
            missing.append(str(depth))
    if missing:
        raise SystemExit(f"Missing {len(missing)} inputs, starting with {missing[:4]}. "
                         "Only the two final shots are bundled. Try bash build.sh sample")
    if dest.exists() or tmp.exists():
        raise FileExistsError(f"Move {dest} or {tmp} before re-rendering.")
    music = Path(["北京", "融水"][m] + ("·片尾" if ending else "") + ".wav")
    if not music.exists():
        score(m, ending=ending)
    frames = 2 * (cuts[-1] - cuts[indices.start])
    with wave.open(str(music)) as audio:
        if audio.getnframes() * 50 != frames * audio.getframerate():
            raise ValueError(f"Expected {frames/50:.2f}s of PCM audio in {music}")
    init(w)
    cmd = [
        ffmpeg, "-n", "-nostdin", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{w * 9 // 16}",
        "-r", "50", "-i", "-", "-i", str(music),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-preset", "fast", "-crf", "14", "-threads", "7", "-movflags", "faststart",
        "-c:a", "aac", "-b:a", "256k", str(tmp),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc:
        for i in indices:
            setshot(m, i)
            n = (cuts[i+1] - cuts[i]) * 2
            for j in range(n):
                arr = draw(m, i, (j + 0.5) / n)
                if not np.all(arr[:, :, 3]):
                    raise ValueError(f"Uncovered area in shot {i}, frame {j}")
                enc.stdin.write(memoryview(arr))
            print(i, labels[m][i], flush=True)
    if enc.returncode:
        raise RuntimeError("Encoding failed")
    sp.run([ffmpeg, "-v", "error", "-xerror", "-i", str(tmp), "-f", "null", "-"], check=True)
    report = run(tmp, m, ending)
    report["file"] = str(dest)
    Path("qa").mkdir(exist_ok=True)
    path = Path("qa", ("ending" if ending else "final") + str(m) + ".json")
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    if report["frames"] != frames or report["fps"] != 50 or report["missed_cuts"]:
        raise RuntimeError(f"Check timing in {path}")
    tmp.rename(dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", type=int, choices=[0, 1])
    p.add_argument("ffmpeg")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--ending", action="store_true")
    g.add_argument("--full", action="store_true")
    args = p.parse_args()
    render(args.edition, args.ffmpeg, args.ending)
