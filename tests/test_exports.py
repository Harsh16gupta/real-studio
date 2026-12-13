import json
from zipfile import ZipFile

import pytest

from real_studio.delivery import audit_zip
from real_studio.drafts import produce
from real_studio.exports import deliver
from real_studio.media import digest, probe
from real_studio.scenes import scan


def test_approved_delivery(edit, tmp_path):
    scan(edit["shots"][0]["asset"], tags="drifting horizon", cuts="")
    folder = produce(edit["music"], 7, 66157)["folder"]
    review = tmp_path / "review.json"
    data = {
        name: dict(
            reviewer="synthetic fixture",
            manifest=digest(folder / name / "manifest.json"),
            creative=True,
            listening=True,
            phone=True,
            rights=True,
            caption="test",
        )
        for name in ("eclipse", "passage")
    }
    for patch in ({"phone": False}, {"manifest": "0" * 64}, {"rights": False}):
        review.write_text(json.dumps({"eclipse": data["eclipse"] | patch}))
        with pytest.raises(ValueError, match="stale"):
            deliver(folder.name, review)
    review.write_text(json.dumps(data))
    archive = deliver(folder.name, review)["archive"]
    audit_zip(archive)
    with ZipFile(archive) as z:
        z.extractall(tmp_path / "out")
        reports = json.loads(z.read("delivery.json"))
        for name in data:
            a, b = reports[name]["files"]
            assert a["size"] == [1080, 1920] and a["picture"] == b["picture"]
            assert len(probe(tmp_path / "out" / name / "silent.mp4")["streams"]) == 1
