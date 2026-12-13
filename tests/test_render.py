import json
from pathlib import Path

import pytest

from real_studio import render
from real_studio.media import digest
from real_studio.plan import validate


def test_render_and_preserve(edit, tmp_path, monkeypatch):
    path = tmp_path / "plan"
    edit["fps"] = "30000/1001"
    path.write_text(json.dumps(edit))
    rev = validate(path)["revision"]
    result = render.render(rev)
    folder = Path(result["directory"])
    file = folder / "preview.mp4"
    assert digest(file) == result["files"]["preview.mp4"]["sha256"]

    def fail(*args):
        raise ValueError("injected")

    monkeypatch.setattr(render, "verify", fail)
    with pytest.raises(ValueError, match="injected"):
        render.render(rev)
    assert digest(file) == result["files"]["preview.mp4"]["sha256"]
    assert list(folder.parent.iterdir()) == [folder]


def test_clock():
    assert render.stamp(59999) == "0:01:00.00"
