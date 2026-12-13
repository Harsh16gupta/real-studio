"""Low-resolution local onset and phrase proposals. Keep trim points in source samples."""

import json
import math
import wave
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from .catalog import asset
from .media import INPUT, run, tool
from .plan import fingerprint, store_json
from .workspace import private_path

STEP = 50


def features(samples):
    energy = []
    crossings = []
    for i in range(0, len(samples), 400):
        block = samples[i : i + 400]
        crossings.append(
            sum((a < 0) != (b < 0) for a, b in zip(block, block[1:], strict=False))
        )
        energy.append(round(math.sqrt(sum(x * x for x in block) / len(block)) / 32768, 5))
    peak = max(energy, default=0)
    beats = []
    phrases = []
    quiet = 0
    for i, value in enumerate(energy):
        if value < max(0.001, peak * 0.08):
            quiet += 1
            continue
        if quiet >= 4 or i == 0:
            phrases.append(i * STEP)
        quiet = 0
        if (i == 0 or value - energy[i - 1] > 0.22 * peak) and (
            not beats or i * STEP - beats[-1] >= 200
        ):
            beats.append(i * STEP)
    return dict(
        energy=energy,
        crossings=crossings,
        beats=beats,
        phrases=phrases,
        step=STEP,
        weak=len(phrases) < 2 or len(beats) < 3,
        silent=peak < 0.001,
    )


def analyze(src):
    version = run(tool("ffmpeg"), "-version").decode().split()[2]
    key = fingerprint(["audio-v2", src["hash"], version])
    path = private_path("cache", "audio", key + ".json")
    if path.exists():
        try:
            data = json.loads(path.read_bytes())
            if data["checksum"] == fingerprint(data["features"]):
                return path, data["features"]
        except (ValueError, KeyError, TypeError):
            pass
        from uuid import uuid4

        path.rename(path.with_suffix("." + uuid4().hex + ".corrupt"))
    stream = src["streams"]["audio"]
    if stream["ms"] > 1800000:
        raise ValueError("Use a master up to 30 minutes")
    pcm = run(
        tool("ffmpeg"),
        "-v",
        "error",
        *INPUT,
        "-i",
        src["path"],
        "-map",
        f"0:{stream['index']}",
        "-ac",
        "1",
        "-ar",
        "8000",
        "-f",
        "s16le",
        "-",
        timeout=600,
    )
    result = features(array("h", pcm))
    store_json(path, dict(checksum=fingerprint(result), features=result))
    return path, result


def ranges(data, total, duration=None, start=None, end=None):
    if start is not None and end is not None:
        if duration is not None and duration != end - start:
            raise ValueError("Duration conflicts with locks")
        duration = end - start
    if duration is None:
        duration = min(18000, (end if end is not None else total) - (start or 0))
    if not 0 < duration <= total:
        raise ValueError("Duration must fit the master")
    if end is not None or start is not None:
        starts = [end - duration if end is not None else start]
    else:
        starts = sorted(
            {
                0,
                total - duration,
                *data["phrases"],
                *data["beats"],
                *(t - duration for t in data["phrases"]),
            }
        )
    energy = data["energy"]
    ranked = []
    for s in starts:
        if s < 0 or s + duration > total:
            continue
        e = s + duration
        middle = energy[s // STEP : max(s // STEP + 1, e // STEP)]
        if not middle:
            continue
        peak = max(middle)
        score = (
            sum(middle) / len(middle) + 0.5 * (peak - middle[-1]) + 0.25 * (peak - middle[0])
        )
        if s in data["phrases"]:
            score += peak * 0.3
        if e in data["phrases"]:
            score += peak * 0.3
        ranked.append(
            dict(
                start=s,
                end=e,
                peak_ms=s // STEP * STEP + middle.index(peak) * STEP,
                entrance="phrase" if s in data["phrases"] else "manual or energy onset",
                ending="quiet" if middle[-1] <= peak * 0.25 else "check sustain",
                score=score,
            )
        )
    selected = []
    for item in sorted(ranked, key=lambda r: -r["score"]):
        if all(abs(item["start"] - p["start"]) >= duration * 0.75 for p in selected):
            selected.append(item)
        if len(selected) == 3:
            break
    if not selected:
        raise ValueError("Locked range outside master")
    return selected


def moments(
    identifier: str,
    duration: int | None = None,
    start: int | None = None,
    end: int | None = None,
):
    """Rank excerpts or audition exact locked boundaries in master milliseconds."""
    src = asset(identifier, "music", preview=True)
    path, data = analyze(src)
    stream = src["streams"]["audio"]
    rate = int(stream["sample_rate"])
    rows = ranges(data, stream["ms"], duration, start, end)
    for row in rows:
        a, b = [round(row[k] * rate / 1000) for k in ("start", "end")]
        key = fingerprint([path.stem, a, b])
        dest = private_path("cache", "auditions", key + ".wav")
        dest.parent.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=dest.parent) as tmp:
            wav = Path(tmp) / "audition.wav"
            run(
                tool("ffmpeg"),
                "-v",
                "error",
                *INPUT,
                "-i",
                src["path"],
                "-map",
                f"0:{stream['index']}",
                "-af",
                f"atrim=start_sample={a}:end_sample={b},asetpts=PTS-STARTPTS",
                "-ac",
                "2",
                "-c:a",
                "pcm_s16le",
                wav,
            )
            with wave.open(str(wav)) as f:
                if abs(f.getnframes() - (b - a)) > rate / 30 or not f.getnframes():
                    raise ValueError("Decoded audio shorter than lock")
            wav.replace(dest)
        row.update(rate=rate, start_sample=a, end_sample=b, audition=dest)
    return dict(map=path, weak=data["weak"], silent=data["silent"], candidates=rows)
