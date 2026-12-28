"""Turns one photo into a clean JPEG: upright, sRGB, resized, no metadata."""

import io
import os
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

from .presets import Preset


def to_srgb(img: Image.Image, warnings: list[str]) -> Image.Image:
    """RGB pixels in the sRGB color space, with transparency placed on white."""
    if img.mode.startswith(("I", "F")):
        raise ValueError(f"unsupported image type ({img.mode})")
    icc = img.info.get("icc_profile")
    alpha = None
    if img.has_transparency_data:
        img = img.convert("RGBA")
        alpha = img.getchannel("A")
        img = img.convert("RGB")
    elif img.mode == "P":
        img = img.convert("RGB")

    if icc:
        # Without this, wide-color photos look dull once the profile is gone.
        try:
            profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            img = ImageCms.profileToProfile(img, profile, ImageCms.createProfile("sRGB"), outputMode="RGB")
        except (ImageCms.PyCMSError, OSError):
            warnings.append("couldn't convert the color profile, so colors may shift")
    img = img.convert("RGB")

    # A new image carries over the pixels only, never the metadata.
    clean = Image.new("RGB", img.size, "white")
    clean.paste(img, mask=alpha)
    return clean


def crop_to(img: Image.Image, ratio: float, focus: float) -> Image.Image:
    """Crop to width/height `ratio`. `focus` picks the vertical position: 0 is the top, 1 the bottom."""
    width, height = img.size
    if width / height > ratio:
        new_width = max(1, round(height * ratio))
        left = (width - new_width) // 2
        return img.crop((left, 0, left + new_width, height))
    new_height = max(1, min(height, round(width / ratio)))
    top = round((height - new_height) * focus)
    return img.crop((0, top, width, top + new_height))


def fit(img: Image.Image, preset: Preset, focus: float, warnings: list[str]) -> Image.Image:
    """Crop and shrink for a preset. Small photos are never enlarged."""
    if preset.size:
        width, height = preset.size
        img = crop_to(img, width / height, focus)
        if img.width < width or img.height < height:
            warnings.append(f"smaller than {width}x{height}, kept at {img.width}x{img.height}")
            return img
        return img.resize(preset.size, Image.Resampling.LANCZOS)
    if preset.longest and max(img.size) > preset.longest:
        img.thumbnail((preset.longest, preset.longest), Image.Resampling.LANCZOS)
    return img


def process(source: Path, target: Path, preset: Preset, focus: float = 0.35) -> tuple[tuple[int, int], list[str]]:
    """Write a clean copy of `source` to `target`. Returns its size and any warnings."""
    warnings: list[str] = []
    with Image.open(source) as original:
        upright = ImageOps.exif_transpose(original)
        img = fit(to_srgb(upright, warnings), preset, focus, warnings)

    # Write next to the target first, so a failure never leaves half a photo.
    partial = target.with_name(f".{target.name}.part")
    try:
        img.save(partial, "JPEG", quality=preset.quality, optimize=True, progressive=True)
        os.replace(partial, target)
    finally:
        partial.unlink(missing_ok=True)
    return img.size, warnings
