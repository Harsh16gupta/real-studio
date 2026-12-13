from pathlib import Path

import pytest

from real_studio.media import run, tool


@pytest.fixture
def room(monkeypatch, tmp_path):
    home = tmp_path / "workspace"
    monkeypatch.setenv("REAL_STUDIO_HOME", str(home))
    return home


@pytest.fixture
def clip(tmp_path, room):
    if not Path(".tools/bin/ffmpeg").is_file():
        pytest.skip("requires local media build")
    path = tmp_path / "ਪੰਜਾਬी clip.mp4"
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        "testsrc2=s=180x320:r=30:d=2",
        "-f",
        "lavfi",
        "-i",
        "sine=duration=2",
        "-c:v",
        "libx264",
        "-c:a",
        "aac",
        path,
    )
    return path
