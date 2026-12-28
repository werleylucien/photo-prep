from dataclasses import dataclass


@dataclass(frozen=True)
class Preset:
    """`size` crops to an exact shape; `longest` only limits the longest side."""

    quality: int
    longest: int | None = None
    size: tuple[int, int] | None = None


PRESETS = {
    "web": Preset(quality=82, longest=2000),
    "portrait": Preset(quality=85, size=(1080, 1350)),
    "square": Preset(quality=85, size=(1080, 1080)),
    "full": Preset(quality=95),
}
