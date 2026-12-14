"""Create a self-contained, editable copy of the V3 photographic project."""
import argparse
from pathlib import Path
from shutil import copytree, ignore_patterns

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination", type=Path, help="A new directory outside the skill")
    dest = p.parse_args().destination.expanduser().resolve()
    template = Path(__file__).resolve().parents[1] / "assets/v3"
    if template == dest or template in dest.parents:
        p.error("Choose a directory outside the template")
    copytree(template, dest, ignore=ignore_patterns(
        "__pycache__", "*.dylib", "*.wav", "*.mp4", "qa", ".DS_Store"
    ))
    print(dest)
