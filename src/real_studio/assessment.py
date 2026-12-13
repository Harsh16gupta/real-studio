"""Measure a rendered candidate before it becomes a collection choice."""

from PIL import Image

from .contracts import Review
from .delivery import inspect_media
from .media import INPUT, probe, run, tool
from .scenes import change


def assess(path, record, song, hook, brief):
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
        review=report.save().stem,
        technical=report.technical,
        findings=findings,
        stats=stats,
        seam=round(seam, 4),
        unobserved=["listening", "spelling", "subject", "phone", "creative preference"],
    )
