import json

import pytest

from real_studio.catalog import intake
from real_studio.drafts import produce
from real_studio.media import run, tool
from real_studio.scenes import scan


def test_response(edit, tmp_path, clip):
    scan(edit["shots"][0]["asset"], tags="drifting horizon night", cuts="")

    def take(layout):
        folder = produce(edit["music"], 0, 66150, layout=layout)["folder"]
        return json.loads((folder / "passage" / "manifest.json").read_bytes())

    with pytest.raises(ValueError, match="distinct"):
        take("cut")
    hold = take("auto")
    second = tmp_path / "night.mp4"
    run(tool("ffmpeg"), "-v", "error", "-i", clip, "-vf", "hflip", second)
    scan(
        intake(second, "footage", "test", approved=True, evidence="test")["id"],
        tags="night",
        cuts="",
    )
    cut = take("cut")
    split = take("split")
    assert cut["source"]["layout"] == "cut"
    assert len({s["video"] for s in (hold, cut, split)}) == 3
    assert len({s["aac"] for s in (hold, cut, split)}) == 1


def test_auto_loop_revision(edit, tmp_path, clip, monkeypatch):
    from real_studio import drafts

    scan(edit["shots"][0]["asset"], tags="drifting horizon", cuts="")
    second = tmp_path / "night.mp4"
    run(tool("ffmpeg"), "-v", "error", "-i", clip, "-vf", "negate", second)
    scan(
        intake(second, "footage", "test", approved=True, evidence="test")["id"],
        tags="night",
        cuts="",
    )
    real = drafts.assess

    def measure(*args):
        report = real(*args)
        split = args[1]["source"] and args[1]["source"]["layout"] == "split"
        report.update(seam=0.01 if split else 0.35, findings=[] if split else ["loop"])
        return report

    monkeypatch.setattr(drafts, "assess", measure)
    result = produce(edit["music"], 0, 66150)["folder"]
    assert (result / "original" / "preview.mp4").is_file()
    data = json.loads((result / "collection.json").read_bytes())
    assert data["reviews"]["passage"]["stop"] == "Reduced loop jump"
    assert data["records"][1]["source"]["layout"] == "split"
    locked = produce(edit["music"], 0, 66150, layout="cut")["folder"]
    assert not (locked / "original").exists()
