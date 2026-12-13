"""Inspect decoded V2 previews and revise type without reranking or sourcing."""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from PIL import Image

from .contracts import Brief, Hook, Review
from .delivery import inspect_media
from .drafts import render_draft
from .hooks import Map, audition
from .media import INPUT, digest, probe, run, tool
from .plan import store_json
from .scenes import change
from .workspace import private_path


def read_record(model, key):
    path = private_path("productions", "v2", model.__name__, key + ".json")
    value = model.model_validate_json(path.read_bytes())
    if value.revision != key:
        raise ValueError("Stale record")
    return value


def load_draft(collection, variation):
    if not re.fullmatch("[a-f0-9]{32}", collection) or variation not in ("eclipse", "passage"):
        raise ValueError("Unknown draft")
    folder = private_path("productions", "v2", "drafts", collection, variation)
    record = json.loads((folder / "manifest.json").read_bytes())
    video = folder / "preview.mp4"
    if digest(video) != record["video"] or digest(folder / "text.ass") != record["lettering"]:
        raise ValueError("Changed draft")
    hook = read_record(Hook, record["hook"])
    song = read_record(Map, hook.song)
    hook.verify(song)
    brief = read_record(Brief, record["brief"])
    if brief.variation != variation or brief.hook != hook.revision:
        raise ValueError("Stale brief")
    return video, record, song, hook, brief


def critique(collection: str, variation: str = "eclipse"):
    """Measure a private draft and retain creative and rights decisions separately."""
    path, record, song, hook, brief = load_draft(collection, variation)
    stats = inspect_media(path)
    video, audio = probe(path)["streams"]
    expected = (hook.end - hook.start) / song.rate
    findings = []
    if abs(float(audio["duration"]) - expected) > 0.025 or int(video["nb_frames"]) != round(
        expected * 30
    ):
        findings.append("0 ms · critical · clock drift · rebuild from the locked WAV")
    if stats["silent"] or stats["clipping_risk"]:
        findings.append("0 ms · critical · check source level before revising gain")
    step = 54 * 96 * 3
    raw = run(
        tool("ffmpeg"),
        "-v",
        "error",
        *INPUT,
        "-i",
        path,
        "-vf",
        "scale=54:96",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    )
    frames = [
        Image.frombytes("RGB", (54, 96), raw[i : i + step]) for i in range(0, len(raw), step)
    ]
    seam = change(frames[-1], frames[0])
    if seam > 0.12:
        findings.append(f"{round(expected * 1000)} ms · inspect loop · match opening luminance")
    for span in stats["check_spans"]:
        if span.startswith("black_start") or (brief.shot and span.startswith("freeze_start")):
            findings.append(f"{span} s · inspect hold · check shot handles")
    report = Review(
        version=2,
        scene=record["scene"],
        artifact=record["video"],
        findings=tuple(findings),
        modalities=("decoded video", "audio meters"),
        technical=not any("critical" in f for f in findings),
    )
    return dict(
        review=report.save(),
        findings=findings,
        stats=stats,
        seam=round(seam, 4),
        unobserved=["listening", "spelling", "subject", "phone", "creative preference"],
    )


def revise(collection: str, instruction: str, variation: str = "eclipse", budget: int = 1):
    """Apply one scoped motion instruction or return the preserved parent."""
    video, record, song, hook, brief = load_draft(collection, variation)
    command = instruction.lower().strip()
    if command == "undo":
        if not record.get("parent"):
            raise ValueError("No earlier revision")
        return dict(folder=load_draft(record["parent"], variation)[0].parents[1])
    intents = {"hold the last word": "hold", "raise the last word": "rise"}
    if command not in intents or brief.shot:
        raise ValueError("Choose hold the last word or raise the last word on eclipse")
    if not 0 <= budget <= 3:
        raise ValueError("Use a budget from zero to three")
    if record.get("depth", 0) >= budget or brief.type_intent == intents[command]:
        return dict(folder=video.parents[1], stopped="budget or no change")
    words = record.get("words")
    if not words:
        raise ValueError("This earlier draft has no editable text record")
    child = brief.model_copy(update=dict(type_intent=intents[command], turn=command))
    audio = audition(song, hook)
    root = video.parents[2]
    dest = root / uuid4().hex
    with TemporaryDirectory(dir=root) as tmp:
        work = Path(tmp) / "child"
        work.mkdir()
        _, new = render_draft(
            work / variation,
            song,
            hook,
            child,
            None,
            audio,
            words,
            parent=collection,
            depth=record.get("depth", 0) + 1,
        )
        if any(
            new[k] != record[k] for k in ("hook", "font", "audio", "aac", "seed", "turn_ms")
        ):
            raise ValueError("Revision conflicts with locks")
        if new["video"] == record["video"]:
            return dict(folder=video.parents[1], stopped="unchanged output")
        store_json(
            work / "collection.json",
            dict(hook=hook.model_dump(), records=[new], parent=collection, rights="pending"),
        )
        work.rename(dest)
    return dict(folder=dest, review=critique(dest.name, variation))
