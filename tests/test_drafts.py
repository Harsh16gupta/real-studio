import json

import pytest

from real_studio.catalog import intake
from real_studio.director import direct, taste
from real_studio.drafts import produce
from real_studio.hooks import choose, song_map
from real_studio.inspiration import techniques
from real_studio.scenes import scan


def test_joined_drafts(edit):
    music = edit["music"]
    fallback = produce(music, 7, 66157)
    assert len(fallback["drafts"]) == 1
    scan(edit["shots"][0]["asset"], tags="drifting horizon", cuts="")
    result = produce(music, 7, 66157)
    assert all(p.is_file() for p in result["drafts"])
    data = json.loads((result["folder"] / "collection.json").read_bytes())
    a, b = data["records"]
    assert a["aac"] == b["aac"] and a["video"] != b["video"]
    assert a["hook"] == b["hook"] == fallback["hook"]
    assert data["hook"]["start"] == 7 and data["hook"]["end"] == 66157
    assert (
        a["video"]
        == json.loads((fallback["folder"] / "eclipse" / "manifest.json").read_bytes())["video"]
    )
    with pytest.raises(ValueError):
        produce(music, 7, 66157, copy="in|{bad}|data")
    with pytest.raises(ValueError, match="safe area"):
        produce(music, 7, 66157, copy="a|b|" + "x" * 100)


def test_project_memory(edit, clip):
    hook = choose(song_map(edit["music"]), 0, 44100)
    scan(intake(clip, "reference", "fixture")["id"], cuts="")
    key = techniques()[0]["id"]
    assert taste("one", key, "favor")[0]["decision"] == "favor"
    assert taste("two") == []
    taste("one", key, "dislike")
    assert direct(hook, "one", "sea")[0].inspiration == ()
    assert direct(hook, "one", "sea", key)[0].inspiration == (key,)
    assert taste("one", decision="reset") == []
    with pytest.raises(ValueError):
        direct(hook, "one", "sea", "stale")
