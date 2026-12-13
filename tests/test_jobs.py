import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from real_studio import plan
from real_studio.jobs import batch, stage
from real_studio.plan import validate


def test_parallel_and_corruption(edit, tmp_path):
    path = tmp_path / "plan"
    path.write_text(json.dumps(edit))
    rev = validate(path)["revision"]
    with ThreadPoolExecutor(2) as pool:
        rows = list(pool.map(lambda _: batch([rev], "prepare")[0], range(2)))
    assert sorted(r["analysis"]["reused"] for r in rows) == [False, True]
    old = rows[0]
    audio = Path(next(iter(old["analysis"]["files"])))
    audio.write_text("broken")
    rebuilt = batch([rev], "prepare")[0]
    assert not rebuilt["analysis"]["reused"]
    edit["style"]["size"] = 91
    edit["parent"] = rev
    path.write_text(json.dumps(edit))
    updated = batch([validate(path)["revision"]], "prepare")[0]
    assert updated["picture"]["reused"] and updated["analysis"]["reused"]
    assert not updated["text"]["reused"]


@pytest.mark.parametrize("error", [KeyboardInterrupt(), OSError(28, "full disk")])
def test_cancel_and_resume(room, tmp_path, error):
    def fail():
        raise error

    log = tmp_path / "log"
    with pytest.raises(type(error)):
        stage("key", "test", fail, {}, log)
    assert json.loads(log.read_bytes())["test"]["status"] in ("failed", "cancelled")
    out = tmp_path / "out"
    out.write_text("verified")
    assert stage("key", "test", lambda: [out], {}, log)["status"] == "done"
    assert stage("key", "test", fail, {}, log)["status"] == "done"


def test_lossless_track(edit, tmp_path):
    edit["fps"] = "30000/1001"
    path = tmp_path / "edit"
    path.write_text(json.dumps(edit))
    first = validate(path)["revision"]
    a = batch([first])[0]
    track = next(Path(k) for k in a["frames"]["files"] if k.endswith(".mkv"))
    stamp = track.stat().st_mtime_ns
    edit["style"]["size"] = 98
    edit["parent"] = first
    path.write_text(json.dumps(edit))
    second = validate(path)["revision"]
    b = batch([second])[0]
    assert b["frames"]["reused"] and b["analysis"]["reused"]
    assert not b["text"]["reused"] and not b["preview"]["reused"]

    def preview_hash(job):
        return next(v for k, v in job["preview"]["files"].items() if k.endswith("preview.mp4"))

    assert preview_hash(a) != preview_hash(b)
    assert track.stat().st_mtime_ns == stamp
    track.write_bytes(b"corrupt")
    rebuilt = batch([second])[0]
    assert not rebuilt["frames"]["reused"] and rebuilt["preview"]["reused"]
    assert track.stat().st_size > 1000


def test_font_file_change(edit, tmp_path, monkeypatch):
    """A replacement font file must invalidate text even when the ASS is identical."""
    path = tmp_path / "edit"
    path.write_text(json.dumps(edit))
    before = validate(path)["revision"]
    batch([before], "prepare")
    # Simulate an updated file under the same family without changing any installed fonts.
    monkeypatch.setattr(plan, "digest", lambda path: "a" * 64)
    after = validate(path)["revision"]
    assert before != after
    updated = batch([after], "prepare")[0]
    assert updated["picture"]["reused"] and updated["analysis"]["reused"]
    assert not updated["text"]["reused"]
