import pytest
from PIL import Image

from helpers import make_photo
from photo_prep.cli import main


@pytest.fixture
def folders(tmp_path):
    source = tmp_path / "in"
    source.mkdir()
    return source, tmp_path / "out"


def run(source, out, *options):
    return main([str(source), "--out", str(out), *options])


def test_folder_keeps_originals_unchanged(folders):
    source, out = folders
    make_photo(source / "a.jpg")
    make_photo(source / "B.PNG")
    (source / "notes.txt").write_text("not a photo")
    before = {p.name: p.read_bytes() for p in source.iterdir()}
    assert run(source, out) == 0
    assert sorted(p.name for p in out.iterdir()) == ["B.jpg", "a.jpg"]
    assert before == {p.name: p.read_bytes() for p in source.iterdir()}


def test_one_bad_file_does_not_stop_the_rest(folders, capsys):
    source, out = folders
    (source / "a.jpg").write_bytes(b"broken")
    make_photo(source / "b.jpg")
    assert run(source, out) == 1
    assert [p.name for p in out.iterdir()] == ["b.jpg"]
    assert "failed  a.jpg" in capsys.readouterr().err


def test_dry_run_writes_nothing(folders):
    source, out = folders
    make_photo(source / "a.jpg")
    assert run(source, out, "--dry-run") == 0
    assert not out.exists()


def test_skips_existing_unless_told_to_overwrite(folders):
    source, out = folders
    make_photo(source / "a.jpg")
    out.mkdir()
    (out / "a.jpg").write_bytes(b"mine")
    assert run(source, out) == 0
    assert (out / "a.jpg").read_bytes() == b"mine"
    assert run(source, out, "--overwrite") == 0
    assert Image.open(out / "a.jpg").size == (300, 200)


def test_stops_when_two_photos_share_a_name(folders, capsys):
    source, out = folders
    make_photo(source / "a.jpg")
    make_photo(source / "a.png")
    assert run(source, out) == 2
    assert not out.exists()
    assert "both be saved as a.jpg" in capsys.readouterr().err


def test_never_overwrites_an_original(folders):
    source, _ = folders
    photo = make_photo(source / "a.jpg")
    before = photo.read_bytes()
    assert run(source, source, "--overwrite") == 2
    assert run(photo, source, "--overwrite") == 2
    assert photo.read_bytes() == before


def test_reports_bad_arguments(folders, tmp_path):
    source, out = folders
    assert run(source, out) == 2  # empty folder
    assert run(tmp_path / "missing.jpg", out) == 2
    with pytest.raises(SystemExit):
        run(source, out, "--focus", "2")
