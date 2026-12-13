import wave

import pytest

from real_studio.audio import features, moments, ranges
from real_studio.catalog import intake
from real_studio.media import run, tool


def test_features():
    assert features([0] * 8000)["silent"]
    assert features([10000] * 8000)["weak"]
    data = features(([0] * 3600 + [15000] * 400) * 5)
    assert data["beats"] == data["phrases"] == [450, 950, 1450, 1950, 2450]
    assert len(ranges(data, 2500, 500)) == 3


def test_conflict():
    data = features([0] * 8000)
    assert ranges(data, 1000)[0]["end"] == 1000
    for args in [(2000,), (500, 0, 800), (500, -1), (500, 600)]:
        with pytest.raises(ValueError):
            ranges(data, 1000, *args)


@pytest.mark.parametrize("rate", [44100, 48000])
def test_exact(clip, tmp_path, rate):
    path = tmp_path / "audio.wav"
    run(tool("ffmpeg"), "-v", "error", "-i", clip, "-ar", str(rate), path)
    ident = intake(path, "music", "test", approved=True, evidence="fixture")["id"]
    result = moments(ident, start=51, end=1789)
    t = result["map"].stat().st_mtime_ns
    assert result == moments(ident, start=51, end=1789)
    assert result["map"].stat().st_mtime_ns == t
    row = result["candidates"][0]
    with wave.open(str(row["audition"])) as f:
        assert f.getnframes() == round(rate * 1.789) - round(rate * 0.051)
