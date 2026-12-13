import json
from fractions import Fraction

from real_studio.catalog import asset
from real_studio.choreography import project
from real_studio.cues import save_cues
from real_studio.drafts import produce
from real_studio.plan import Span


def test_word_motion(edit):
    lines = [
        dict(
            start=100,
            end=1600,
            text="Two notes",
            uncertain=False,
            words=[
                dict(start=100, end=450, text="Two", uncertain=False),
                dict(start=1200, end=1600, text="notes", uncertain=False),
            ],
        )
    ]
    rev = save_cues(lines, asset(edit["music"]), "en", "fixture")["revision"]
    result = produce(edit["music"], cue_revision=rev, quote="Two notes")
    folder = result["folder"] / "eclipse"
    cues = json.loads((folder / "manifest.json").read_bytes())["cues"]
    assert [(c["first"], c["last"]) for c in cues] == [(0, 10), (33, 45)]
    assert "Stay" not in (folder / "text.ass").read_text()
    hook = Span(start=9600, end=72000)
    assert all(c["clipped"] for c in project(lines, hook, 48000, Fraction(30000, 1001)))
    lines[0]["words"][0]["uncertain"] = True
    lines[0]["text"] = "शाम ਹਵਾ"
    assert project(lines, hook, 48000)[0]["text"] == "शाम ਹਵਾ"
