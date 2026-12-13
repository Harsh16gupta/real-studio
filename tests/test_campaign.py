import json

import pytest

from real_studio.campaign import campaign
from real_studio.plan import validate


def test_ten_songs(edit, tmp_path, room):
    p = tmp_path / "edit"
    p.write_text(json.dumps(edit))
    revision = validate(p)["revision"]
    seed = dict(
        song="track",
        title="same",
        priority=40,
        release="2027-01-01",
        hook="Chorus",
        cover_hash="a" * 64,
        revision=revision,
        approved_revision=revision,
        cleared=True,
        artist_copy="approved copy",
        editorial="draft",
    )
    rows = [dict(seed, song=f"track-{i}") for i in range(10)]
    rows[2]["skip"] = True
    rows[3]["cleared"] = False
    rows[4]["agreement"] = "test"
    rows[4]["repeat_reason"] = "recurring image"
    rows[5]["approved_revision"] = "f" * 64
    p.write_text(json.dumps(rows))
    first = campaign(p)
    assert first == campaign(p)
    assert first["groups"]["review"] == ["track-0", "track-4"]
    assert first["groups"]["permissions"] == ["track-3", "track-5"]
    result = json.loads(first["matrix"].read_bytes())["rows"]
    assert not result[0]["official"] and result[0]["copy"] == "draft"
    assert result[4]["official"] and result[4]["copy"] == "approved copy"
    assert len(result[1]["duplicates"]) == 3
    assert not (room / "productions/renders").exists()
    rows[4]["cleared"] = False
    p.write_text(json.dumps(rows))
    second = campaign(p)
    assert first != second and first["matrix"].is_file()
    assert "track-4" in second["groups"]["permissions"]


def test_duplicate_id(tmp_path):
    p = tmp_path / "campaign"
    row = dict(
        song="same",
        title="title",
        release="2027-01-01",
        hook="chorus",
        revision="a" * 64,
        cover_hash="c" * 64,
        priority=25,
    )
    p.write_text(json.dumps([row, row]))
    with pytest.raises(ValueError, match="unique"):
        campaign(p)
