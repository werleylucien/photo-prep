import argparse
import sys
from pathlib import Path

from .presets import PRESETS
from .process import process


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="photo-prep", description="Make a clean, resized copy of a photo.")
    parser.add_argument("photo", type=Path)
    parser.add_argument("--preset", choices=PRESETS, default="web")
    parser.add_argument("--out", type=Path, required=True, help="folder for the finished photo")
    args = parser.parse_args(argv)

    target = args.out / f"{args.photo.stem}.jpg"
    if target.exists():
        print(f"error: {target} already exists", file=sys.stderr)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    (width, height), warnings = process(args.photo, target, PRESETS[args.preset])
    print(f"{target} ({width}x{height})")
    for warning in warnings:
        print(f"  warning: {warning}")
    return 0
