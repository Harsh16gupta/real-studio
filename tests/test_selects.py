import pytest
from PIL import Image

from real_studio.catalog import intake
from real_studio.selects import bars, geometry, select


def test_crop():
    v = dict(width=1920, height=1080, rotation=0)
    c = geometry(v, 1)
    assert (c["left"], c["width"], c["scale"]) == (1312, 608, 1.7778)
    assert geometry(v, wide=True)["width"] == 1920
    v["rotation"] = 90
    assert geometry(v)["scale"] == 1
    assert geometry(dict(width=1080, height=1920, rotation=0)) == geometry(v)


def test_borders():
    img = Image.new("RGB", (90, 160))
    img.paste("white", (0, 20, 90, 140))
    assert bars(img)


def test_sheet(clip):
    ident = intake(clip, "reference", "example")["id"]
    for pair in [(800, 500), (0, 2001), (-1, 400)]:
        with pytest.raises(ValueError):
            select(ident, *pair)
    s = select(ident, 0, 2000)
    assert not s["approved"] and "reference" in s["sheet"].parts
    assert Image.open(s["sheet"]).size == (540, 320)
    assert s["times"] == [0, 1000, 1966]
