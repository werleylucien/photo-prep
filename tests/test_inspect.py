from helpers import make_photo
from photo_prep.cli import main


def test_reports_private_details_before_but_not_after(tmp_path, capsys):
    photo = make_photo(tmp_path / "a.jpg")
    assert main(["inspect", str(photo)]) == 0
    assert capsys.readouterr().out == "a.jpg: location, camera\n"

    main([str(photo), "--out", str(tmp_path / "out")])
    capsys.readouterr()
    main(["inspect", str(tmp_path / "out")])
    assert capsys.readouterr().out == "a.jpg: nothing private found\n"


def test_reports_unreadable_files(tmp_path, capsys):
    (tmp_path / "a.jpg").write_bytes(b"broken")
    assert main(["inspect", str(tmp_path)]) == 1
    assert "failed  a.jpg" in capsys.readouterr().err
