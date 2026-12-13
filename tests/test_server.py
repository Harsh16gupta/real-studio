import hashlib
from types import SimpleNamespace

import pytest

from real_studio import server
from real_studio.catalog import asset


@pytest.fixture
def client(room):
    app = server.create_app("z" * 32)
    app.config.update(TESTING=True, SERVER_NAME="127.0.0.1:8787")
    c = app.test_client()
    c.environ_base.update(HTTP_ORIGIN="http://127.0.0.1:8787", HTTP_X_STUDIO="1")
    assert c.post("/login", data="z" * 32).status_code == 200
    return c


def begin(client, buf, **args):
    spec = dict(size=len(buf), sha256=hashlib.sha256(buf).hexdigest(), role="reference")
    return client.post("/uploads", json=spec | args)


def test_transfer(client, clip):
    buf = clip.read_bytes()
    row = begin(client, buf).json
    url = "/uploads/" + row["id"]
    for _ in range(2):
        assert client.put(url + "?offset=0", data=buf[:200]).json["offset"] == 200
    assert client.put(url + "?offset=0", data=b"wrong").status_code == 409
    assert client.post(url).status_code == 409
    assert begin(client, buf).json["offset"] == 200
    assert client.put(url + "?offset=200", data=buf[200:]).status_code == 200
    receipt = client.post(url).json
    assert receipt == begin(client, buf).json
    assert asset(receipt["asset"])["role"] == "reference"
    assert client.post("/logout").status_code == 200
    assert client.get(url).status_code == 401
    assert begin(client, buf).status_code == 401


def test_reject(client):
    url = "/uploads/" + begin(client, b"bad").json["id"]
    client.put(url + "?offset=0", data=b"xxx")
    assert client.post(url).status_code == 422
    assert client.get(url).json["offset"] == 0
    client.put(url + "?offset=0", data=b"bad")
    assert client.post(url).status_code == 400
    assert begin(client, b"a", path="../evil").status_code == 400
    assert client.get("/uploads/..").status_code == 404
    assert (
        client.post("/uploads", headers={"Origin": "https://outside.invalid"}).status_code
        == 403
    )
    assert client.put(url + "?offset=0", data=b"x" * (server.CHUNK + 1)).status_code == 413


def test_quota(client, monkeypatch):
    monkeypatch.setattr(server.shutil, "disk_usage", lambda path: SimpleNamespace(free=5))
    assert begin(client, b"bad").status_code == 507


def test_review_flow(client, edit):

    library = client.get("/library").json
    assert len(library) == 2 and all("path" not in a for a in library)
    music = edit["music"]
    selection = client.post("/auditions", json=dict(music=music, start=100, end=1100)).json
    assert selection["wave"]
    audio = "/listen/" + selection["candidates"][0]["audition"]
    assert client.get(audio).status_code == 200
    draft = dict(
        music=music,
        footage=edit["shots"][0]["asset"],
        start=100,
        end=1100,
        lines=[],
        font="Noto Serif",
        size=82,
        y=0.4,
        note="first",
    )
    assert client.post("/drafts", json=draft | dict(end=50)).status_code == 400
    assert client.post("/drafts", json=draft | dict(path="/tmp/hidden")).status_code == 400
    row = client.post("/drafts", json=draft).json
    assert row == client.get("/drafts/" + music).json[0]
    assert client.post("/drafts", json=draft).status_code == 409
    src = "/watch/" + music + "/" + row["revision"]
    assert client.get(src, headers={"Range": "bytes=0-99"}).status_code == 206
    assert "attachment" in client.get(src + "?download").headers["Content-Disposition"]
    client.post("/logout")
    for url in [src, audio, "/drafts/" + music, "/library"]:
        assert client.get(url).status_code == 401
