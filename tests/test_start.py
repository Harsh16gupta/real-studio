from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from typer.testing import CliRunner

from real_studio.cli import app, start


@pytest.fixture
def home(tmp_path, monkeypatch):
    path = tmp_path / "private room"
    monkeypatch.setenv("REAL_STUDIO_HOME", str(path))
    return path


def test_keep_decisions_and_isolate_reels(home):
    runner = CliRunner()
    args = ["start", "track-01", "--reel", "rain"]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    song = home / "productions/track-01/song.md"
    rain = song.parent / "reels/rain/edit.md"
    assert (rain.parent / "../../song.md").samefile(song)
    assert "track-01 / rain" in rain.read_text()
    assert "Owner intent and locks" in song.read_text()
    assert "Planned variations" in song.read_text()
    assert "Link the hook ID" in rain.read_text()
    assert "type-only design" in rain.read_text()
    song.write_text("Locked take 2")
    rain.write_text("Hold the last frame")
    assert runner.invoke(app, args).exit_code == 0
    assert runner.invoke(app, [*args[:-1], "home"]).exit_code == 0
    assert song.read_text() == "Locked take 2"
    assert rain.read_text() == "Hold the last frame"
    assert "track-01 / home" in (song.parent / "reels/home/edit.md").read_text()


def test_default_directory(tmp_path, monkeypatch):
    monkeypatch.delenv("REAL_STUDIO_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert CliRunner().invoke(app, ["start", "test"]).exit_code == 0
    folder = tmp_path / "Videos/Real Studio/productions/test"
    assert (folder / "song.md").is_file()
    assert not (folder / "reels").exists()
    assert folder.stat().st_mode & 0o077 == 0


@pytest.mark.parametrize("bad", ["", "../public", "/tmp/music", ".", "a/b", "a" * 65])
def test_invalid_id_is_rejected_before_writes(home, bad):
    result = CliRunner().invoke(app, ["start", "track", "--reel", bad])
    assert result.exit_code != 0
    assert not home.exists()


def test_refuse_git_and_symlink(home, tmp_path):
    home.mkdir()
    (home / ".git").mkdir()
    runner = CliRunner()
    assert runner.invoke(app, ["start", "test"]).exit_code != 0
    assert not (home / "productions").exists()
    (home / ".git").rmdir()
    (home / "productions").symlink_to(tmp_path)
    assert runner.invoke(app, ["start", "test"]).exit_code != 0
    assert not (tmp_path / "test").exists()


def test_multiple_reels_share_one_brief(home: Path):
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda number: start("album", f"cut-{number}"), range(6)))
    folder = home / "productions/album"
    assert (folder / "song.md").read_text().startswith("# album")
    assert len(list(folder.glob("reels/*/edit.md"))) == 6
