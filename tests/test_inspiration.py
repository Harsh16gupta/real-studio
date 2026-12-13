import pytest

from real_studio import inspiration as lib
from real_studio.catalog import asset, intake
from real_studio.media import run, tool
from real_studio.scenes import scan


def test_resume(clip, tmp_path, monkeypatch):
    folder = tmp_path / "batch"
    folder.mkdir()
    for n in range(98):
        (folder / f"{n}.mp4").write_bytes(clip.read_bytes())
    sub = folder / "other"
    sub.mkdir()
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-i",
        clip,
        "-c",
        "copy",
        "-metadata:s:v",
        "rotate=90",
        sub / "1.mp4",
    )
    bad = folder / "bad"
    bad.write_bytes(b"invalid")
    with monkeypatch.context() as m:
        m.setattr(lib, "scan", lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
        with pytest.raises(KeyboardInterrupt):
            lib.inspire(folder)
    result = lib.inspire(folder)
    assert result["counts"] == dict(verified=2, duplicate=97, failed=1)
    assert len({i["id"] for i in result["items"] if i["id"]}) == 99
    assert len(lib.techniques("opening")) == 2
    monkeypatch.setattr(lib, "scan", lambda *_: pytest.fail("reanalyzed"))
    bad.write_bytes(clip.read_bytes())
    assert lib.inspire(folder, retry=True)["counts"] == dict(verified=2, duplicate=98)
    assert lib.inspire(folder)["counts"] == dict(verified=2, duplicate=98)
    bad.unlink()
    lib.inspire(folder)
    assert asset(result["items"][0]["id"])["role"] == "reference"


def test_research(clip):
    for role in ["reference", "footage"]:
        item = intake(clip, role, "test", approved=role == "footage", evidence="test")
        scan(item["id"], tags="drifting sunset", cuts="")
    assert not lib.research("drifting", 2001)["candidates"]
    assert not lib.research("running", 500)["candidates"]
    assert [r["id"] for r in lib.research("sunset", 1500)["candidates"]] == [item["id"]]
