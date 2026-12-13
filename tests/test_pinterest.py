import json

import pytest
from typer.testing import CliRunner

from real_studio import pinterest
from real_studio.cli import app


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("REAL_STUDIO_HOME", str(tmp_path / "studio"))
    monkeypatch.delenv("PINTEREST_ACCESS_TOKEN", raising=False)

    def offline(*args, **kwargs):
        pytest.fail("Unexpected network call")

    monkeypatch.setattr(pinterest, "HTTPSConnection", offline)


def cli(*args):
    return CliRunner().invoke(app, ["pinterest", *args])


def test_private_offline_links(tmp_path):
    urls = [f"https://in.pinterest.com/pin/{n}/?shared=private" for n in range(5)]
    assert cli("add", "demo", *urls, "--note", "title in the sky").exit_code == 0
    assert "Kept" in cli("add", "demo", "https://pinterest.com/pin/0/").output
    result = cli("list", "demo")
    assert result.exit_code == 0 and result.output.count("title in the sky") == 5
    assert "private" not in result.output
    assert "No saved" in cli("list", "another").output
    files = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert len(files) == 5
    for f in files:
        assert f.suffix == ".json"
        row = json.loads(f.read_text())
        assert row["role"] == "reference-only" and "?" not in row["url"]


def test_board_and_short_links():
    assert (
        cli(
            "add", "demo", "https://pin.it/Xa7", "https://www.pinterest.com/user/boards-2/"
        ).exit_code
        == 0
    )
    assert "pin.it/Xa7" in cli("list", "demo").output
    assert "boards-2" in cli("list", "demo").output


@pytest.mark.parametrize(
    "bad",
    [
        "https://pinterest.com.example.org/pin/3/",
        "https://pinterest.com@foo.invalid/pin/33",
        "http://pin.it/77",
        "file:///tmp/video",
        "https://www.pinterest.com/pin/abc",
        "https://pin.it/x\nbad",
    ],
)
def test_invalid_batch_does_not_write(bad, tmp_path):
    assert cli("add", "demo", "https://pin.it/123", bad).exit_code != 0
    assert not list(tmp_path.rglob("*.json"))


def test_bad_workspace(tmp_path):
    home = tmp_path / "studio" / "productions" / "test"
    home.mkdir(parents=True)
    (home / "inspiration").symlink_to(tmp_path)
    assert cli("add", "test", "https://pin.it/x").exit_code != 0
    assert cli("add", "../public", "https://pin.it/x").exit_code != 0
    assert not list(tmp_path.rglob("*.json"))


def test_missing_token_and_invalid_board(monkeypatch):
    assert "PINTEREST_ACCESS_TOKEN" in cli("live").output
    monkeypatch.setenv("PINTEREST_ACCESS_TOKEN", "test-secret")
    assert cli("live", "--board-id", "../123").exit_code != 0


def fake_api(monkeypatch, pages, status=200):
    calls = []

    class Stub:
        def __init__(self, host, timeout):
            assert host == "api.pinterest.com" and timeout > 0

        def request(self, method, path, headers):
            assert method == "GET" and headers == {"Authorization": "Bearer test-secret"}
            calls.append(path)

        def getresponse(self):
            self.status = status
            return self

        def read(self, limit):
            return json.dumps(pages.pop(0)).encode()

        def close(self):
            pass

    monkeypatch.setenv("PINTEREST_ACCESS_TOKEN", "test-secret")
    monkeypatch.setattr(pinterest, "HTTPSConnection", Stub)
    return calls


def test_live_is_transient(monkeypatch, tmp_path):
    calls = fake_api(
        monkeypatch,
        [
            {"items": [{"id": "123", "name": "Evenings"}]},
            {"items": [{"id": "1", "title": "Warm"}], "bookmark": "a+b"},
            {
                "items": [
                    {"id": "1"},
                    {"id": "2", "title": "Night\nsky", "media": {"url": "private"}},
                ]
            },
        ],
    )
    assert "Evenings" in cli("live").output
    result = cli("live", "--board-id", "123", "--limit", "2")
    assert result.exit_code == 0
    assert calls == [
        "/v5/boards?page_size=25",
        "/v5/boards/123/pins?page_size=2",
        "/v5/boards/123/pins?page_size=2&bookmark=a%2Bb",
    ]
    assert result.output.count("pinterest.com/pin/") == 2
    assert "Night sky" in result.output and "private" not in result.output
    assert "test-secret" not in result.output
    assert not list(tmp_path.rglob("*"))


@pytest.mark.parametrize("status", [301, 401, 403, 429, 503])
def test_no_secret_or_retry(monkeypatch, status):
    calls = fake_api(monkeypatch, [], status)
    result = cli("live")
    assert result.exit_code != 0 and str(status) in result.output
    assert len(calls) == 1 and "test-secret" not in result.output
