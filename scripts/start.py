"""Copy editable sources into a new project. No foreign code or downloads."""

from pathlib import Path
import sys, shutil, subprocess as sp


def main(directory):
    dest = Path(directory).resolve()
    dest.mkdir(parents=True, exist_ok=False)
    for src in (Path(__file__).resolve().parents[1] / "assets").iterdir():
        if src.suffix in (".py", ".mm", ".metal"):
            shutil.copy2(src, dest)
    sp.run(
        [
            "clang++",
            "-O3",
            "-fobjc-arc",
            "-framework",
            "Foundation",
            "-framework",
            "Metal",
            "-dynamiclib",
            "glaze.mm",
            "-o",
            "glaze.dylib",
        ],
        cwd=dest,
        check=True,
    )
    print(dest)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: start.py NEW_DIRECTORY")
    main(sys.argv[1])
