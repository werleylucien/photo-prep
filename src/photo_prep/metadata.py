"""Reports which private details a photo carries, without printing them."""

from pathlib import Path

from PIL import ExifTags, Image

MAKE, MODEL, DATE = 0x010F, 0x0110, 0x0132
DATE_TAKEN, SERIAL = 0x9003, 0xA431
LATITUDE, LONGITUDE = 2, 4


def inspect(path: Path) -> dict[str, bool]:
    with Image.open(path) as img:
        exif = img.getexif()
        details = exif.get_ifd(ExifTags.IFD.Exif)
        gps = exif.get_ifd(ExifTags.IFD.GPSInfo)
        return {
            "location": LATITUDE in gps or LONGITUDE in gps,
            "camera": any(tag in exif for tag in (MAKE, MODEL)) or SERIAL in details,
            "date": DATE in exif or DATE_TAKEN in details,
            # XMP is free-form text from editing apps, and can repeat any of the above.
            "editing data (XMP)": any(key in img.info for key in ("xmp", "XML:com.adobe.xmp")),
        }
