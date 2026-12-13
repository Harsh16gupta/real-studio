import pytest

from real_studio.catalog import intake, record_usage
from real_studio.media import run, tool
from real_studio.scenes import scan, search


def test_cuts(clip, tmp_path):
    f = tmp_path / "flash.mp4"
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        "color=black:s=180x320:r=10:d=2",
        "-vf",
        "drawbox=c=white:t=fill:enable='eq(n,3)+gte(n,10)'",
        "-c:v",
        "libx264",
        f,
    )
    a = intake(f, "footage", "a", evidence="test", approved=True)
    assert scan(a["id"], "quiet mountain")["boundaries"] == [0, 300, 400, 1000, 2000]
    scan(a["id"], cuts="1000")
    assert scan(a["id"])["boundaries"] == [0, 1000, 2000]
    record_usage(a["sha256"], 0, 700, "test")
    assert search("quiet mountain", unused=True)[0]["start"] == 1000
    assert len(search("mountain", unused=True)) == 1
    with pytest.raises(ValueError):
        scan(a["id"], cuts="500,400")
    assert len(search("mountain")) == 2


def test_groups(clip, tmp_path):
    other = tmp_path / "other.mp4"
    run(tool("ffmpeg"), "-v", "error", "-i", clip, "-c:v", "libx264", other)
    for f in [clip, other]:
        scan(intake(f, "footage", "test", evidence="test", approved=True)["id"], "blue")
    scan(intake(clip, "reference", "test")["id"], "blue")
    rows = search("blue")
    assert len(rows) == 2 and rows == search("blue")
    assert len(search("blue", references=True)) == 1
    assert rows[0]["group"] == rows[1]["group"]
