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
    cut = take("auto")
    split = take("split")
    assert cut["source"]["layout"] == "cut"
    assert len({s["video"] for s in (hold, cut, split)}) == 3
    assert len({s["aac"] for s in (hold, cut, split)}) == 1
