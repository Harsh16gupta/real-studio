import json

import pytest

from real_studio.catalog import asset, intake
from real_studio.drafts import produce
from real_studio.media import run, tool
from real_studio.scenes import scan


def test_motion_matte(edit, tmp_path):
    shot = asset(edit["shots"][0]["asset"])
    scan(shot["id"], tags="drifting horizon", cuts="")
    path = tmp_path / "mask.mkv"
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        "nullsrc=s=180x320:r=30:d=1.5",
        "-vf",
        "geq=lum='if(lt(abs(X-10*N),19),235,16)':cb=128:cr=128",
        "-c:v",
        "ffv1",
        path,
    )
    mask = intake(path, "footage", "synthetic", approved=True, evidence="test")
    track = tmp_path / "track.json"
    data = dict(
        version=1,
        source=shot["id"],
        digest=shot["hash"],
        start=0,
        anchor=0.5,
        matte=mask["id"],
        matte_digest=mask["sha256"],
        confidence=0.95,
    )

    def render(**changes):
        track.write_text(json.dumps(data | changes))
        folder = produce(edit["music"], 0, 66150, track=track)["folder"]
        return json.loads((folder / "passage" / "manifest.json").read_bytes())

    high = render()
    low = render(confidence=0.1)
    assert high["video"] != low["video"] and high["aac"] == low["aac"]
    assert "Static" in low["occlusion"]
    for changes in (dict(source="old"), dict(anchor=0.2), dict(matte_digest="0" * 64)):
        with pytest.raises(ValueError):
            render(**changes)
