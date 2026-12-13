from zipfile import ZipFile

import pytest

from real_studio.delivery import audit_zip, inspect_media
from real_studio.media import run, tool


def test_detect_silence_and_hold(clip, tmp_path):
    out = tmp_path / "hold.mp4"
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        "color=black:s=180x320:d=1",
        "-f",
        "lavfi",
        "-i",
        "anullsrc=d=1",
        "-c:v",
        "libx264",
        "-c:a",
        "aac",
        out,
    )
    r = inspect_media(out)
    assert r["silent"] and any("freeze" in v for v in r["check_spans"])
    out.write_bytes(out.read_bytes()[:400])
    with pytest.raises(ValueError):
        inspect_media(out)


def test_bad_hash(tmp_path):
    archive = tmp_path / "package.zip"
    with ZipFile(archive, "w") as f:
        f.writestr("checksums.json", '{"item":"bad"}')
        f.writestr("item", "original")
    with pytest.raises(ValueError):
        audit_zip(archive)
