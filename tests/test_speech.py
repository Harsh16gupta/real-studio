from types import SimpleNamespace

import pytest

from real_studio.speech import proposals, transcribe


def test_no_model(room):
    with pytest.raises(ValueError, match="Missing local"):
        transcribe("unused")


def test_uncertain_words():
    a = SimpleNamespace(start=0.1, end=0.55, word=" Light")
    b = SimpleNamespace(start=0.5, end=0.95, word=" passes")
    lines = proposals([SimpleNamespace(words=[a, b], text="Light passes")], 200, 1000)
    assert lines[0]["start"] == 300 and lines[0]["end"] == 1000
    assert lines[0]["words"][1]["start"] == 750
    assert all(w["uncertain"] for w in lines[0]["words"])
    with pytest.raises(ValueError):
        proposals([], 0, 100)


def test_suggestion_route(room, monkeypatch, tmp_path):
    from real_studio import review
    from real_studio.server import create_app

    path = tmp_path / "suggest"
    path.write_text('{"language":"en","lines":[{"start":300,"end":940,"text":"Light"}]}')
    monkeypatch.setattr(review, "transcribe", lambda *a: dict(path=path))
    app = create_app("z" * 32)
    app.config.update(SERVER_NAME="127.0.0.1:8787")
    c = app.test_client()
    c.environ_base.update(HTTP_ORIGIN="http://127.0.0.1:8787", HTTP_X_STUDIO="1")
    args = dict(music="test", start=200, end=1100)
    assert c.post("/suggest", json=args).status_code == 401
    c.post("/login", data="z" * 32)
    result = c.post("/suggest", json=args)
    assert result.json == dict(language="en", lines=[dict(start=100, end=740, text="Light")])
