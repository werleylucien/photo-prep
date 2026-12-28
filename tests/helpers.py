"""Photos generated in code, so no real photo or location ends up in the repo."""

from PIL import Image

ORIENTATION, MAKE, GPS = 0x0112, 0x010F, 0x8825


def make_photo(path, size=(300, 200), color=(200, 30, 30), orientation=1, private=True, **save):
    img = Image.new("RGB", size, color)
    exif = Image.Exif()
    exif[ORIENTATION] = orientation
    if private:
        exif[MAKE] = "TestCam"
        exif.get_ifd(GPS).update({1: "N", 2: (1.0, 2.0, 3.0), 3: "W", 4: (4.0, 5.0, 6.0)})
    img.save(path, exif=exif, **save)
    return path
