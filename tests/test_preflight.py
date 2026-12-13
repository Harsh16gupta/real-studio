import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from real_studio import preflight
from real_studio.cli import app
from real_studio.media import tool as preflight_tool


@pytest.mark.parametrize("stage", ["ffprobe", "encode", "decode", "workspace"])
def test_failure_cleanup(stage, tmp_path, monkeypatch):
    home = tmp_path / "room"
    monkeypatch.setenv("REAL_STUDIO_HOME", str(home))
    if stage == "workspace":
        home.touch()
    monkeypatch.setattr(preflight, "tool", lambda name, path: "fake")
    monkeypatch.setattr(preflight, "inspect_file", lambda *args: None)

    def fake(*args, **kwargs):
        if stage == "decode" and "-xerror" in args or stage == "encode" and "libx264" in args:
            raise ValueError("sensitive-marker")
        return b"ffmpeg version 1 libx264"

    monkeypatch.setattr(preflight, "run", fake)
    if stage == "ffprobe":
        monkeypatch.setattr(
            preflight, "tool", lambda name, path: preflight_tool(name, path) if path else "fake"
        )
    result = CliRunner().invoke(
        app, ["preflight", "--json", "--ffprobe", str(tmp_path / "missing")]
    )
    assert result.exit_code == 1 and "sensitive-marker" not in result.output
    assert json.loads(result.stdout)[-1]["check"] == stage
    assert home.is_file() or not list(home.iterdir())


def test_actual_preview(tmp_path, monkeypatch):
    if not Path(".tools/bin/ffmpeg").exists():
        pytest.skip("requires local media tools")
    monkeypatch.setenv("REAL_STUDIO_HOME", str(tmp_path))
    result = CliRunner().invoke(app, ["preflight", "--profile", "preview"])
    assert result.exit_code == 0 and "decode pass" in result.stdout
    assert not list(tmp_path.iterdir())
