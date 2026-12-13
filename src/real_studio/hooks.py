"""Local phrase hypotheses. Never infer lyric meaning from loudness."""

import json
import wave
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import model_serializer

from .audio import STEP, analyze
from .catalog import asset
from .contracts import Hook, SongMap
from .media import INPUT, run, tool
from .plan import Key, Span, fingerprint
from .structure import continuous
from .workspace import private_path


class Phrase(Span):
    model_config = {"frozen": True}
    family: Key
    strength: float
    text: str = ""
    entrance_lift: float = 0.0
    similarity: float = 0.0

    @model_serializer(mode="wrap")
    def serialize(self, handler):
        # Preserve revisions created before continuous-mix evidence was added.
        data = handler(self)
        if not self.entrance_lift and not self.similarity:
            data.pop("entrance_lift", None)
            data.pop("similarity", None)
        return data


class Map(SongMap):
    phrases: tuple[Phrase, ...]
    beats: tuple[int, ...]
    cue_revision: Key | None
    vocal_evidence: str = "unknown"
    confidence: str = "acoustic estimate"


def cue_data(key, master_hash):
    data = json.loads(private_path("productions", "cues", key + ".json").read_bytes())
    if fingerprint(data) != key or data["hash"] != master_hash:
        raise ValueError("Stale cues")
    return data


def song_map(identifier, cue_revision=None):
    src = asset(identifier, "music", preview=True)
    path, data = analyze(src)
    return map_features(identifier, src, path.stem, data, cue_revision)


def map_features(identifier, src, analysis, data, cue_revision=None):
    stream = src["streams"]["audio"]
    rate = int(stream["sample_rate"])
    total = stream["ms"]
    energy = data["energy"]

    def sample(ms):
        return round(ms * rate / 1000)

    if cue_revision:
        rows = cue_data(cue_revision, src["hash"])["lines"]
    else:
        edges = sorted({0, *data["phrases"], total})
        rows = [dict(start=a, end=b, text="") for a, b in zip(edges, edges[1:], strict=False)]
        for a, b in zip(edges, edges[1:], strict=False):
            if b - a > 40000 or (len(edges) == 2 and b - a > 12000):
                rows.extend(continuous(data, a, b))
        rows.sort(key=lambda r: r["start"])
    phrases = []
    by_start = {}
    for row in rows:
        a, b, text = row["start"], row["end"], row["text"]
        lo, hi = a // STEP, (b + STEP - 1) // STEP
        if not text:
            hi = min(hi, len(energy))
            threshold = max(0.001, max(energy[lo:hi], default=0) * 0.08)
            while lo < hi and energy[lo] < threshold:
                lo += 1
            while hi > lo and energy[hi - 1] < threshold:
                hi -= 1
            if hi <= lo:
                continue
            a, b = lo * STEP, min(b, hi * STEP)
        levels = energy[lo:hi]
        peak = max(levels, default=0)
        # Coarse contour plus zero-crossing density distinguishes equal-level tones.
        shape = []
        for i in range(8):
            j = i * len(levels) // 8
            k = max(j + 1, (i + 1) * len(levels) // 8)
            shape.append(
                (
                    round(4 * sum(levels[j:k]) / (k - j) / max(0.001, peak)),
                    round(sum(data["crossings"][lo + j : lo + k]) / (k - j) / 6),
                )
            )
        family = fingerprint(" ".join(text.casefold().split()) or [round((b - a) / 250), shape])
        if row.get("match") in by_start:
            family = by_start[row["match"]]
        by_start[row["start"]] = family
        phrases.append(
            Phrase(
                start=sample(a),
                end=sample(b),
                family=family,
                strength=round(sum(levels) / max(1, len(levels)), 5),
                text=text,
                entrance_lift=row.get("lift", 0.0),
                similarity=row.get("similarity", 0.0),
            )
        )
    return Map(
        version=2,
        master=identifier,
        digest=src["hash"],
        analysis=analysis,
        rate=rate,
        samples=sample(total),
        phrases=tuple(phrases),
        cue_revision=cue_revision,
        beats=tuple(sample(t) for t in data["beats"] if t < total),
    )


def choose(song, start=None, end=None, quote=None, occurrence=None):
    counts = Counter(p.family for p in song.phrases)
    candidates = sorted(
        enumerate(song.phrases),
        key=lambda x: (counts[x[1].family] > 1, x[1].strength, x[1].end - x[1].start),
        reverse=True,
    )
    mode = "owner"
    if start is not None or end is not None:
        if start is None or end is None or quote is not None or occurrence is not None:
            raise ValueError("Use both sample locks alone")
        reason = "Exact owner interval"
    else:
        if quote is not None:
            matches = [
                i
                for i, p in enumerate(song.phrases)
                if quote.strip() and quote.casefold() in p.text.casefold()
            ]
            if occurrence is None and len(matches) == 1:
                occurrence = matches[0]
            if occurrence not in matches:
                raise ValueError(f"Choose a matching occurrence from {matches}")
        if occurrence is None:
            mode = "automatic"
            eligible = [
                i
                for i, p in candidates
                if p.strength >= 0.001
                and p.end - p.start >= song.rate
                and p.end - p.start <= song.rate * 40
                and (counts[p.family] > 1 or p.text or len(candidates) > 1)
            ]
            if not eligible:
                raise ValueError("Weak evidence. Supply a sample range or timed lines")
            occurrence = eligible[0]
        if not 0 <= occurrence < len(song.phrases):
            raise ValueError("Unknown occurrence")
        phrase = song.phrases[occurrence]
        start, end = phrase.start, phrase.end
        reason = "Owner choice" if mode == "owner" else "Recurrence then mean energy"
        reason += f". {counts[phrase.family]} occurrence(s). Delivery and meaning unjudged"
    hook = Hook(
        version=2,
        song=song.revision,
        start=start,
        end=end,
        mode=mode,
        reason=reason,
        occurrence=str(occurrence) if occurrence is not None else None,
        alternatives=tuple(str(i) for i, _ in candidates if i != occurrence),
    )
    hook.verify(song)
    return hook


def audition(song, hook):
    hook.verify(song)
    src = asset(song.master, "music", preview=True)
    if src["hash"] != song.digest:
        raise ValueError("Changed master")
    dest = private_path("cache", "auditions", hook.revision + ".wav")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        wav = Path(tmp) / "lock.wav"
        run(
            tool("ffmpeg"),
            "-v",
            "error",
            *INPUT,
            "-i",
            src["path"],
            "-map",
            f"0:{src['streams']['audio']['index']}",
            "-af",
            f"atrim=start_sample={hook.start}:end_sample={hook.end},asetpts=PTS-STARTPTS",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            wav,
            timeout=600,
        )
        with wave.open(str(wav)) as f:
            if f.getnframes() != hook.end - hook.start or f.getframerate() != song.rate:
                raise ValueError("Decoded audio cannot satisfy exact lock")
        wav.replace(dest)
    return dest


def hooks(
    identifier: str,
    cue_revision: str | None = None,
    start: int | None = None,
    end: int | None = None,
    quote: str | None = None,
    occurrence: int | None = None,
):
    """Rank whole phrases or audition an exact source sample interval."""
    song = song_map(identifier, cue_revision)
    path = song.save()
    hook = choose(song, start, end, quote, occurrence)
    return dict(
        map=path, selection=hook.save(), hook=hook.model_dump(), audio=audition(song, hook)
    )
