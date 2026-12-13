import hashlib
import socket
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from real_studio import server
from real_studio.catalog import asset
from real_studio.cli import app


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


def test_busy_port_does_not_announce_a_session():
    with socket.create_server(("127.0.0.1", 0)) as listener:
        port = listener.getsockname()[1]
        result = CliRunner().invoke(app, ["serve", "--port", str(port)])
        assert result.exit_code == 1
        assert f"Port {port} is already in use" in result.output
        assert "--port 0" in result.output
        assert "Session code" not in result.output
        assert "Traceback" not in result.output


def test_auto_port_matches_login_origin(monkeypatch):
    bound = []

    def start(studio, *, sockets, **kwargs):
        host, port = sockets[0].getsockname()
        assert host == "127.0.0.1" and port > 0
        bound.append(port)
        origin = f"http://{host}:{port}"
        response = studio.test_client().post(
            "/login",
            base_url=origin,
            data="x" * 32,
            headers={"Origin": origin, "X-Studio": "1"},
        )
        assert response.status_code == 200
        return SimpleNamespace(run=lambda: None, close=lambda: None)

    monkeypatch.setattr(server.secrets, "token_urlsafe", lambda n: "x" * 32)
    monkeypatch.setattr(server, "create_server", start)
    result = CliRunner().invoke(app, ["serve", "--port", "0"])
    assert result.exit_code == 0
    assert f"http://127.0.0.1:{bound[0]}" in result.output
    assert "Session code" in result.output


def upload(client, clip, role, **kwargs):
    data = clip.read_bytes()
    started = begin(client, data, role=role, **kwargs)
    assert started.status_code == 201
    url = "/uploads/" + started.json["id"]
    assert client.put(url + "?offset=0", data=data).status_code == 200
    result = client.post(url)
    assert result.status_code == 200
    return result.json


def test_browser_preview_only(client, clip):
    from real_studio.catalog import intake
    from real_studio.jobs import batch
    from real_studio.render import render

    music = upload(client, clip, "music", label="New song")["asset"]
    shot = upload(client, clip, "footage", label="Clip")["asset"]
    reference = upload(client, clip, "reference")["asset"]
    other = intake(clip, "footage", "private upload")["id"]
    library = client.get("/library").json
    assert {a["id"]: a["label"] for a in library} == {music: "New song", shot: "Clip"}
    for ident in (music, shot):
        row = asset(ident)
        assert not any(row[k] for k in ("approved", "evidence", "attribution"))
    for ident in (shot, reference, other):
        assert client.post("/auditions", json={"music": ident}).status_code == 400
    draft = dict(
        music=music,
        footage=shot,
        start=0,
        end=1000,
        lines=[],
        font="Noto Serif",
        size=82,
        y=0.4,
        note="",
    )
    for ident in (reference, other, music):
        assert client.post("/drafts", json=draft | dict(footage=ident)).status_code == 400
    revision = client.post("/drafts", json=draft).json["revision"]
    with pytest.raises(ValueError, match="approved music"):
        batch([revision], request="final")
    with pytest.raises(ValueError, match="approved music"):
        render(revision, final=True)
    approved = intake(clip, "music", "test", approved=True, evidence="fixture")["id"]
    revision = client.post("/drafts", json=draft | dict(music=approved)).json["revision"]
    with pytest.raises(ValueError, match="approved footage"):
        render(revision, final=True)


def test_old_song_recovered_on_restart(client, clip, room):
    import json

    from real_studio.catalog import database

    old = upload(client, clip, "music")
    meta = room / "inbox" / "transfers" / old["id"] / "request.json"
    info = json.loads(meta.read_bytes())
    info.pop("label")
    meta.write_text(json.dumps(info))
    with database() as db:
        db.execute("DROP TABLE browser_upload")
    assert client.get("/library").json == []
    server.create_app("z" * 32)
    assert client.get("/library").json == [
        dict(id=old["asset"], role="music", label="", duration=2000)
    ]
    assert client.post("/auditions", json=dict(music=old["asset"])).status_code == 200
    assert begin(client, clip.read_bytes(), role="music", label="Renamed").json == old
    assert not asset(old["asset"])["approved"]


def test_upload_label_and_approval(client):
    for label in ("/tmp/a", "a\\b", "song\nname", "x" * 201):
        assert begin(client, b"a", label=label).status_code == 400
    assert begin(client, b"a", role="music", approved=True).status_code == 400
    assert begin(client, b"a", role="reference", approved=True, evidence="a").status_code == 400


def test_collection(client, edit):
    from uuid import uuid4

    request = dict(music=edit["music"], token=str(uuid4()), start=10, end=1510)
    row = client.post("/collections", json=request).json
    assert row["variations"] == ["eclipse"]
    assert client.post("/collections", json=request).json == row
    assert client.post("/collections", json=request | {"end": 1210}).status_code == 409
    path = f"/collections/{edit['music']}/{row['collection']}/"
    assert client.get(path + "passage").status_code == 404
    assert (
        client.get(path + "eclipse?download")
        .headers["Content-Disposition"]
        .startswith("attachment")
    )
    client.post("/logout")
    assert client.get(path + "eclipse").status_code == 401
