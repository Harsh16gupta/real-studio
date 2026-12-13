import shutil

import pytest

from real_studio.catalog import asset, database, intake
from real_studio.media import digest


def test_duplicate(clip):
    key = digest(clip)
    a = intake(clip, "reference", "test")
    assert a["missing_evidence"] and not intake(clip, "reference", "test")["created"]
    b = intake(clip, "music", "fixture", approved=True, evidence="generated", copy=True)
    assert key == a["sha256"] == b["sha256"] == digest(clip)
    assert asset(b["id"], "music")["path"] != str(clip)
    with pytest.raises(ValueError):
        asset(a["id"], "music")
    with database() as db:
        assert db.execute("SELECT count(*) FROM content").fetchone()[0] == 1
    clip.write_bytes(b"changed")
    with pytest.raises(ValueError):
        asset(a["id"])
    assert asset(b["id"])["approved"]


def test_interrupt(clip, room, monkeypatch):
    def fail(src, dest):
        dest.write_bytes(b"partial")
        raise OSError

    monkeypatch.setattr(shutil, "copyfile", fail)
    before = digest(clip)
    with pytest.raises(OSError):
        intake(clip, "music", "test", copy=True)
    assert digest(clip) == before and not list((room / "library/originals").iterdir())


def test_bad_input(room, tmp_path):
    path = tmp_path / "bad"
    with pytest.raises(FileNotFoundError):
        intake(path, "music", "test")
    path.write_bytes(b"damaged")
    with pytest.raises(ValueError):
        intake(path, "footage", "test")
    assert not (room / "database").exists()


def test_no_implicit_approval(room):
    for role in ("reference", "music"):
        with pytest.raises(ValueError):
            intake(room, role, "test", approved=True)
