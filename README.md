# Photo Prep

Resize photos and remove private metadata, such as GPS location, before sharing them.

```console
$ photo-prep inspect beach.jpg
beach.jpg: location, camera, date

$ photo-prep beach.jpg --out ready
wrote  ready/beach.jpg (2000x1500)

$ photo-prep inspect ready
beach.jpg: nothing private found
```

## Install

Needs Python 3.10 or newer. From a copy of this repo:

```bash
pipx install .
```

## Use

```bash
photo-prep ./originals --out ./ready                      # every photo in a folder
photo-prep photo.jpg --out ./ready --preset portrait      # one photo, cropped
photo-prep ./originals --out ./ready --dry-run            # list what would be written
```

| Preset | Result |
|---|---|
| `web` (default) | Longest side up to 2000 px |
| `portrait` | Cropped to 1080 x 1350 |
| `square` | Cropped to 1080 x 1080 |
| `full` | Original size, metadata removed |

`--focus` moves the crop: 0 keeps the top, 1 the bottom. `--overwrite` replaces finished photos from an earlier run.

It reads JPEG, PNG, WebP and TIFF and writes JPEG. Subfolders aren't included.

## What it takes care of

- Originals are never changed, even with `--overwrite`
- Rotation is applied and colors are converted to sRGB before the metadata is dropped, so photos don't turn sideways or dull
- Small photos are never enlarged
- One damaged file doesn't stop the rest

It can't hide what is visible in the picture, such as faces, house numbers or license plates.

## Develop

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

## Credits

By [Werley Lucien](https://www.werleylucien.com). Built with AI assistance from Claude; the commits it worked on are marked as co-authored.
