import json

import pytest

from real_studio.cues import Cue, cues, parse


def test_lrc(edit, tmp_path):
    f = tmp_path / "song.lrc"
    f.write_text("[00:00.05][00:01.00]hello\n[00:00.60]\n[00:01.50]night")
    txt = tmp_path / "artist.txt"
    txt.write_text("सुनो\nਸੁਣੋ\nAaj night")
    a = cues(edit["music"], f, artist_text=txt)
    patch = tmp_path / "patch.json"
    patch.write_text(json.dumps({"1": {"roman": "suno", "uncertain": False}}))
    b = cues(edit["music"], patch, parent=a["revision"])
    before, after = [json.loads(v["path"].read_bytes())["lines"] for v in (a, b)]
    assert before[0] == after[0] and before[2] == after[2]
    assert after[1]["roman"] == "suno" and after[1]["text"] == "ਸੁਣੋ"
    assert after[0]["end"] == 600 and b["review"] == [0, 2]


def test_shift(tmp_path, edit):
    f = tmp_path / "stem.srt"
    f.write_text("1\n00:00:00,150 --> 00:00:00,950\nAaj")
    assert parse(f, 2000, -100)[0]["start"] == 50
    with pytest.raises(ValueError):
        cues(edit["music"], f, shift=-200)


def test_syllables():
    word = dict(text="hello", start=0, end=100)
    item = Cue(**word, words=[dict(**word, syllables=[word])])
    assert item.words[0].uncertain
    with pytest.raises(ValueError):
        Cue(**word, words=[word, word])
