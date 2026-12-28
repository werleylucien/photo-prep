"""Command line: photo-prep PATH --out FOLDER, and photo-prep inspect PATH"""

import argparse
import sys
from pathlib import Path

from PIL import Image

from .metadata import inspect
from .presets import PRESETS
from .process import process

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 2


def find_photos(path: Path) -> list[Path]:
    """The photo itself, or every photo directly inside a folder."""
    if path.is_dir():
        return sorted(p for p in path.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS)
    return [path] if path.is_file() else []


def plan(photos: list[Path], out: Path) -> dict[Path, Path]:
    """Map each photo to its output, refusing anything that would lose a file."""
    targets: dict[Path, Path] = {}
    # Lowercase, because some systems treat A.jpg and a.jpg as one file.
    used: dict[str, Path] = {}
    originals = {photo.resolve() for photo in photos}
    for photo in photos:
        target = out / f"{photo.stem}.jpg"
        clash = used.setdefault(target.name.lower(), photo)
        if clash is not photo:
            raise ValueError(f"{clash.name} and {photo.name} would both be saved as {target.name}")
        if target.resolve() in originals or (target.exists() and target.samefile(photo)):
            raise ValueError(f"{target} is an original. Choose a different --out folder")
        targets[photo] = target
    return targets


def focus_value(text: str) -> float:
    value = float(text)
    if not 0 <= value <= 1:
        raise argparse.ArgumentTypeError("must be from 0 (top) to 1 (bottom)")
    return value


def prepare(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="photo-prep",
        description="Make clean, resized copies of photos. Originals are never changed.",
        epilog="To see which private details a photo carries: photo-prep inspect PATH",
    )
    parser.add_argument("path", type=Path, help="a photo, or a folder of photos")
    parser.add_argument("--out", type=Path, required=True, help="folder for the finished photos")
    parser.add_argument("--preset", choices=PRESETS, default="web", help="output size (default: web)")
    parser.add_argument("--focus", type=focus_value, default=0.35, help="crop position, 0 top to 1 bottom (default: 0.35)")
    parser.add_argument("--dry-run", action="store_true", help="list what would be written, and stop")
    parser.add_argument("--overwrite", action="store_true", help="replace photos already in the output folder")
    args = parser.parse_args(argv)

    if args.out.exists() and not args.out.is_dir():
        return fail(f"{args.out} is not a folder")
    photos = find_photos(args.path)
    if not photos:
        return fail(f"no photos found at {args.path}")
    try:
        targets = plan(photos, args.out)
    except ValueError as error:
        return fail(str(error))

    if not args.dry_run:
        args.out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for photo, target in targets.items():
        if target.exists() and not args.overwrite:
            print(f"skipped  {photo.name}: {target} already exists")
        elif args.dry_run:
            print(f"would write  {target}")
        else:
            try:
                (width, height), warnings = process(photo, target, PRESETS[args.preset], args.focus)
            except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
                failed += 1
                print(f"failed  {photo.name}: {error}", file=sys.stderr)
                continue
            print(f"wrote  {target} ({width}x{height})")
            for warning in warnings:
                print(f"  warning: {warning}")
    if failed:
        print(f"{failed} of {len(photos)} photos failed", file=sys.stderr)
    return 1 if failed else 0


def report(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="photo-prep inspect", description="Show which private details photos carry.")
    parser.add_argument("path", type=Path, help="a photo, or a folder of photos")
    args = parser.parse_args(argv)

    photos = find_photos(args.path)
    if not photos:
        return fail(f"no photos found at {args.path}")
    failed = False
    for photo in photos:
        try:
            found = [name for name, present in inspect(photo).items() if present]
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
            failed = True
            print(f"failed  {photo.name}: {error}", file=sys.stderr)
            continue
        print(f"{photo.name}: {', '.join(found) or 'nothing private found'}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    return report(argv[1:]) if argv[:1] == ["inspect"] else prepare(argv)
