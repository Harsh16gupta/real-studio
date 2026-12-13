import math
import wave
from array import array

import pytest

from real_studio.catalog import intake
from real_studio.cues import save_cues
from real_studio.hooks import audition, choose, song_map


@pytest.mark.parametrize("rate", [44100, 48000])
def test_phrases(tmp_path, room, media_tools, rate):
    path = tmp_path / "test.wav"
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, rate, 0, "NONE", ""))
        for pitch, gain in [(220, 6000), (550, 3000), (220, 20000)]:
            f.writeframes(bytes(rate))
            f.writeframes(
                array(
                    "h",
                    (
                        int(gain * math.sin(2 * math.pi * pitch * i / rate))
                        for i in range(rate * 2)
                    ),
                )
            )
    src = intake(path, "music", "test", approved=True, evidence="fixture")
    song = song_map(src["id"])
    a, b, c = song.phrases
    assert a.family == c.family != b.family
    assert choose(song).start == c.start
    hook = choose(song, b.start + 3, b.end - 7)
    with wave.open(str(audition(song, hook))) as f:
        assert f.getnframes() == rate * 2 - 10
    with pytest.raises(ValueError):
        choose(song, 0, song.samples + 1)
    rev = save_cues(
        [
            dict(start=i, end=i + 1200, text=t)
            for i, t in [(500, "शाम"), (3000, "ਹਵਾ"), (5500, "शाम")]
        ],
        {"streams": src["streams"], "hash": src["sha256"]},
        "und",
        "fixture",
    )
    corrected = song_map(src["id"], rev["revision"])
    with pytest.raises(ValueError, match="matching occurrence"):
        choose(corrected, quote="शाम")
    assert choose(corrected, quote="ਹਵਾ").start == rate * 3
    with pytest.raises(ValueError):
        hook.verify(corrected)
    with pytest.raises(ValueError, match="Weak"):
        choose(song.model_copy(update={"phrases": ()}))
