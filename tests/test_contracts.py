import pytest

from real_studio.baseline import inspect_edit
from real_studio.contracts import Brief, Hook, Scene, SongMap, verify_pair
from real_studio.media import digest


def test_join():
    song = SongMap(
        version=2, master="a", digest="0" * 64, rate=44100, samples=100000, analysis="fixture"
    )
    hook = Hook(
        version=2, song=song.revision, start=1, end=99999, mode="owner", reason="pinned"
    )

    def variation(name, source):
        brief = Brief(
            version=2,
            hook=hook.revision,
            variation=name,
            premise=name,
            opening="still",
            turn="fall",
            ending="return",
            type_intent="hold",
            shot=source and "sky",
        )
        return brief, Scene(version=2, brief=brief.revision, hook=hook.revision, source=source)

    pair = [variation("paper", None), variation("rain", "video")]
    verify_pair(song, hook, pair)
    for invalid in [dict(version=3), dict(extra=True), dict(end=1)]:
        with pytest.raises(ValueError):
            Hook.model_validate(hook.model_dump() | invalid)
    with pytest.raises(ValueError):
        verify_pair(song.model_copy(update={"digest": "1" * 64}), hook, pair)
    with pytest.raises(ValueError):
        verify_pair(song, hook, [pair[0], pair[0]])
    with pytest.raises(ValueError):
        verify_pair(song, hook, [(pair[0][0], pair[1][1]), pair[1]])


def test_baseline(clip, tmp_path):
    key = digest(clip)
    assert inspect_edit(clip, key, clip, key, 2000)["frames"] == 60
    assert inspect_edit(clip, key, clip, key, 1900)["state"] == "timing mismatch"
    assert inspect_edit(clip, "0" * 64, clip, key, 2000)["state"] == "master changed"
    assert inspect_edit(clip, key, tmp_path / "absent", key, 2000)["state"] == "edit missing"
    clip.write_bytes(b"new")
    assert inspect_edit(clip, digest(clip), clip, key, 2000)["state"] == "edit changed"
