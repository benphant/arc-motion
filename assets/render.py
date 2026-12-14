"""Sample the supplied timeline at an integer multiple of its source rate."""

import os, sys, time, subprocess as sp, argparse, shutil, wave
from pathlib import Path
from studio import init, ROOT
import program as show
import numpy as np


def run(m, width, mult, ff, audio, out, codec):
    rate = 25 * mult
    frames = show.cuts[-1] * mult
    assert (
        len(show.cuts) == len(show.sequence(m)) + 1
        and show.cuts[0] == 0
        and all(b > a for a, b in zip(show.cuts, show.cuts[1:]))
    )
    assert width % 32 == 0 and mult > 0
    if audio:
        with wave.open(str(audio)) as wav:
            assert (
                abs(wav.getnframes() / wav.getframerate() - frames / rate) < 0.5 / rate
            ), "Check WAV duration against timebase"
    init(width)
    args = [
        ff,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{width}x{width * 9 // 16}",
        "-r",
        str(rate),
        "-i",
        "-",
    ]
    if audio:
        args += ["-i", str(audio), "-c:a", "aac", "-b:a", "256k"]
    args += ["-c:v", codec]
    if codec == "libx264":
        args += ["-preset", "veryfast", "-crf", "15", "-threads", "7"]
    else:
        args += [
            "-b:v",
            str(int(width * width * rate * 0.115)),
            "-tag:v",
            "hvc1",
            "-realtime",
            "0",
        ]
    args += [
        "-g",
        str(rate * 2),
        "-pix_fmt",
        "yuv420p",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-movflags",
        "+faststart",
    ]
    temp = out.with_suffix(".partial.mp4")
    p = sp.Popen(args + [str(temp)], stdin=sp.PIPE)
    start = time.time()
    try:
        for i, sh in enumerate(show.sequence(m)):
            n = (show.cuts[i + 1] - show.cuts[i]) * mult
            for j in range(n):
                a = show.draw(m, i, (j + 0.5) / n)
                assert (
                    a.shape == (width * 9 // 16, width, 4)
                    and a.dtype == np.uint8
                    and a.flags.c_contiguous
                )
                p.stdin.write(memoryview(a))
            print(f"{i:2d} {sh[0]} {time.time() - start:.1f}s", flush=True)
    finally:
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("Encoder failed")
    temp.replace(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--edition", type=int, default=0)
    ap.add_argument("--width", type=int, default=3840)
    ap.add_argument("--mult", type=int, default=2)
    ap.add_argument("--audio", type=Path)
    ap.add_argument("--ffmpeg", default=shutil.which("ffmpeg") or "ffmpeg")
    ap.add_argument(
        "--codec", default="libx264", choices=["libx264", "hevc_videotoolbox"]
    )
    ap.add_argument("output", type=Path)
    a = ap.parse_args()
    run(a.edition, a.width, a.mult, a.ffmpeg, a.audio, a.output, a.codec)
