import json

import pytest

from real_studio.catalog import intake
from real_studio.plan import Plan, resolve, snapshot, validate


def test_round_trip(edit, tmp_path):
    path = tmp_path / "edit.json"
    edit["fps"] = "30000/1001"
    original = json.dumps(edit)
    path.write_text(original)
    a = validate(path)
    assert validate(path) == a and path.read_text() == original
    assert a["frames"] == 33
    edit["parent"] = a["revision"]
    edit["style"]["size"] = 90
    path.write_text(json.dumps(edit))
    b = validate(path)
    assert b != a and snapshot(b["revision"])["crops"] == snapshot(a["revision"])["crops"]
    edit["shots"][0]["x"] = 0.25
    with pytest.raises(ValueError, match="Locked"):
        resolve(Plan(**edit))


@pytest.mark.parametrize("change", [{"start": 1}, {"end": 5010}, {"x": 2}, {"source": -1}])
def test_bad_shot(edit, change):
    edit["shots"][0].update(change)
    with pytest.raises(ValueError):
        Plan(**edit)


@pytest.mark.parametrize("change", [{"version": 2}, {"offset": -1}, {"offset": 1500}])
def test_bad_plan(edit, change):
    with pytest.raises(ValueError):
        resolve(Plan(**(edit | change)))


def test_permissions_and_missing_glyph(edit, clip):
    edit["lines"][0]["text"] = "\U0010ffff"
    with pytest.raises(ValueError, match="glyph"):
        resolve(Plan(**edit))
    edit["shots"][0]["asset"] = intake(clip, "reference", "example")["id"]
    with pytest.raises(ValueError, match="approved"):
        resolve(Plan(**edit))


def test_reject_font_substitution(edit):
    edit["style"]["font"] = "Real Studio Absent Fixture Family"
    with pytest.raises(ValueError, match="Missing font"):
        resolve(Plan(**edit))
