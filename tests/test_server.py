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
