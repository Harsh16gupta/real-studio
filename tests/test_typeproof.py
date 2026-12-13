import json

from PIL import Image

from real_studio.media import probe
from real_studio.plan import Plan, resolve, validate
from real_studio.render import subtitles
from real_studio.typeproof import placement, typeproof


def test_overlay(edit, tmp_path):
    path = tmp_path / "edit"
    path.write_text(json.dumps(edit))
    rev = validate(path)["revision"]
    result = typeproof(rev, 260)
    folder = result["directory"]
    assert not result["unsafe_lines"]
    a, b = [Image.open(folder / f"{k}.png") for k in ("highlight", "reveal")]
    assert a.tobytes() != b.tobytes()
    assert a.getpixel((0, 0)) == b.getpixel((0, 0))
    assert probe(folder / "highlight.mkv")["streams"][0]["pix_fmt"] == "bgra"


def test_text(edit):
    edit["lines"][0]["text"] = "W" * 60
    plan = Plan(**edit)
    assert placement(plan, resolve(plan)) == [0]
    plan.style.motion = "reveal"
    plan.lines[0].text = "नमस्ते\nਪੰਜਾਬੀ"
    assert r"नमस्ते\Nਪੰਜਾਬੀ" in subtitles(plan)
