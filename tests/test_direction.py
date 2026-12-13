import json

import pytest

from real_studio.catalog import intake
from real_studio.direction import look, treatments
from real_studio.media import run, tool
from real_studio.plan import snapshot, validate


def test_concepts(edit, tmp_path, clip):
    path = tmp_path / "plan"
    path.write_text(json.dumps(edit))
    rev = validate(path)["revision"]
    with pytest.raises(ValueError, match="Locked"):
        treatments(rev, "open", "close", 500)
    edit["locks"] = ["music"]
    path.write_text(json.dumps(edit))
    rev = validate(path)["revision"]
    ident = edit["shots"][0]["asset"]
    with pytest.raises(ValueError, match="distinct"):
        treatments(rev, "open", "close", 500, hero=ident, reply=ident)
    with pytest.raises(ValueError):
        treatments(rev, "open", "close", 500)
    other = tmp_path / "other.mp4"
    run(tool("ffmpeg"), "-v", "error", "-i", clip, "-vf", "hflip", other)
    answer = intake(other, "footage", "test", approved=True, evidence="mock")["id"]
    result = treatments(rev, "open", "close", 500, hero=ident, reply=answer)
    a, b = [snapshot(r["revision"])["plan"] for r in result]
    assert a["music"] == b["music"] and a["offset"] == b["offset"]
    assert a["shots"] != b["shots"] and a["style"] == b["style"]


def test_looks():
    names = ["midnight", "cinematic", "nature", "kinetic", "relatable-pov"]
    assert len({look(k)["size"] for k in names}) == 5
