import pytest

from real_studio.media import LOCAL, run, tool
from real_studio.preflight import inspect_file, sample


@pytest.fixture
def room(monkeypatch, tmp_path):
    home = tmp_path / "workspace"
    monkeypatch.setenv("REAL_STUDIO_HOME", str(home))
    return home


@pytest.fixture(scope="session")
def media_tools(tmp_path_factory):
    if (LOCAL / "ffmpeg").exists():
        return
    try:
        folder = tmp_path_factory.mktemp("capability")
        path = sample(folder, tool("ffmpeg"), "360x640")
        inspect_file(path, tool("ffprobe"), "360x640")
        run(tool("ffmpeg"), "-v", "error", "-xerror", "-i", path, "-f", "null", "-")
    except ValueError:
        pytest.skip("FFmpeg preflight unavailable. Install compatible tools to run media tests")


@pytest.fixture
def clip(tmp_path, room, media_tools):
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


@pytest.fixture
def edit(clip):
    from real_studio.catalog import intake

    def source(role):
        return intake(clip, role, "fixture", approved=True, evidence="test")["id"]

    shot = source("footage")
    return dict(
        version=1,
        music=source("music"),
        offset=50,
        locks=["music", "shots"],
        shots=[dict(asset=shot, start=0, end=501), dict(asset=shot, start=501, end=1100)],
        lines=[dict(start=50, end=1000, text="Test")],
        style=dict(font="Noto Serif"),
    )
