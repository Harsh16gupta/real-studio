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
