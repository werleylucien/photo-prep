import pytest
from PIL import Image

from helpers import GPS, make_photo
from photo_prep.presets import PRESETS
from photo_prep.process import crop_to, process


def test_removes_metadata(tmp_path):
    source = make_photo(tmp_path / "a.jpg", xmp=b"<x:xmpmeta>private</x:xmpmeta>")
    before = Image.open(source)
    assert before.getexif().get_ifd(GPS) and before.info.get("xmp")

    process(source, tmp_path / "out.jpg", PRESETS["web"])
    after = Image.open(tmp_path / "out.jpg")
    assert not dict(after.getexif())
    assert not {"exif", "xmp", "icc_profile", "comment"} & set(after.info)
    assert b"TestCam" not in (tmp_path / "out.jpg").read_bytes()


def test_rotated_photo_comes_out_upright(tmp_path):
    source = make_photo(tmp_path / "a.jpg", size=(300, 200), orientation=6)
    assert process(source, tmp_path / "out.jpg", PRESETS["web"])[0] == (200, 300)


@pytest.mark.parametrize(
    ("preset", "expected"),
    [("web", (2000, 1333)), ("portrait", (1080, 1350)), ("square", (1080, 1080)), ("full", (3000, 2000))],
)
def test_preset_sizes(tmp_path, preset, expected):
    source = make_photo(tmp_path / "a.jpg", size=(3000, 2000))
    size, warnings = process(source, tmp_path / "out.jpg", PRESETS[preset])
    assert size == expected == Image.open(tmp_path / "out.jpg").size
    assert warnings == []


def test_never_enlarges(tmp_path):
    source = make_photo(tmp_path / "a.jpg", size=(400, 300))
    assert process(source, tmp_path / "web.jpg", PRESETS["web"])[0] == (400, 300)
    size, warnings = process(source, tmp_path / "square.jpg", PRESETS["square"])
    assert size == (300, 300)
    assert "smaller than 1080x1080" in warnings[0]


def test_focus_picks_top_or_bottom():
    img = Image.new("RGB", (100, 300), "red")
    img.paste("blue", (0, 200, 100, 300))
    assert crop_to(img, 1, 0).getpixel((50, 50)) == (255, 0, 0)
    assert crop_to(img, 1, 1).getpixel((50, 50)) == (0, 0, 255)


def test_transparency_becomes_white(tmp_path):
    Image.new("RGBA", (50, 50), (255, 0, 0, 0)).save(tmp_path / "a.png")
    process(tmp_path / "a.png", tmp_path / "out.jpg", PRESETS["web"])
    assert min(Image.open(tmp_path / "out.jpg").getpixel((25, 25))) >= 254


def test_failed_photo_leaves_nothing_behind(tmp_path):
    (tmp_path / "bad.jpg").write_bytes(b"not a photo")
    with pytest.raises(OSError):
        process(tmp_path / "bad.jpg", tmp_path / "out.jpg", PRESETS["web"])
    assert [p.name for p in tmp_path.iterdir()] == ["bad.jpg"]
