import json

import pytest

from real_studio.media import probe
from real_studio.picture import framing_for, handles, loop
from real_studio.plan import Plan, validate
from real_studio.render import render


def test_wipe(edit, tmp_path):
    edit["shots"][0]["picture"] = dict(
        transition="wipeleft", handle=200, end_y=0.2, exposure=0.03
    )
    path = tmp_path / "plan"
    path.write_text(json.dumps(edit))
    rev = validate(path)["revision"]
    run = render(rev)
    assert run["files"]["preview.mp4"]["frames"] == 33
    assert json.loads((run["directory"] / "picture.json").read_bytes())[0]["frames"] == 6
    result = loop(rev, run["directory"].name)
    assert len(probe(result["loop"])["streams"]) == 2


def test_handle_warning_and_hdr(edit):
    edit["shots"][0]["picture"] = dict(transition="wiperight", handle=200)
    plan = Plan(**edit)
    extra, notes = handles(plan, [dict(ms=501), dict(ms=700)])
    assert extra == [0, 0] and notes[0]["warning"]
    with pytest.raises(ValueError, match="SDR"):
        framing_for(plan.shots[0], {}, dict(color_transfer="smpte2084"), (540, 960), 15)


def test_mask(edit, tmp_path, clip):
    from real_studio.catalog import intake
    from real_studio.media import run, tool

    matte = tmp_path / "mask.mp4"
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-i",
        clip,
        "-vf",
        "hue=s=0,fps=25",
        "-color_trc",
        "smpte170m",
        "-colorspace",
        "smpte170m",
        "-color_primaries",
        "smpte170m",
        matte,
    )
    ref = intake(matte, "reference", "ref")
    p = dict(transition="mask", handle=200, matte=ref["id"])
    edit["shots"][0]["picture"] = p
    path = tmp_path / "plan"
    path.write_text(json.dumps(edit))
    with pytest.raises(ValueError, match="approved"):
        validate(path)
    approved = intake(matte, "footage", "generated", approved=True, evidence="test")["id"]
    p["matte"] = approved
    edit["shots"][1]["asset"] = approved
    path.write_text(json.dumps(edit))
    result = render(validate(path)["revision"])
    assert result["files"]["preview.mp4"]["frames"] == 33
