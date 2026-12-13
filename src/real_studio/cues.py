"""Timed text is input data, never ASS markup. All timing is in master milliseconds."""

import json
import re
from pathlib import Path

from pydantic import Field, model_validator

from .catalog import asset
from .plan import Span, fingerprint, store_json
from .workspace import private_path


class Unit(Span):
    text: str = Field(min_length=1)
    uncertain: bool = True


def ordered(items, lo, hi):
    for item in items:
        if item.start < lo or item.end > hi or not item.text.strip():
            raise ValueError("Empty, overlapping or out-of-range cue")
        lo = item.end


class Word(Unit):
    syllables: list[Unit] = []

    @model_validator(mode="after")
    def check(self):
        ordered(self.syllables, self.start, self.end)
        return self


class Cue(Unit):
    roman: str = ""
    words: list[Word] = []

    @model_validator(mode="after")
    def check(self):
        ordered(self.words, self.start, self.end)
        return self


def clock(raw):
    parts = raw.replace(",", ".").split(":")
    seconds, _, fraction = parts[-1].partition(".")
    if int(seconds) > 59 or len(fraction) > 3:
        raise ValueError("Invalid timestamp")
    return sum(
        int(p) * 60**i for i, p in enumerate([seconds, *reversed(parts[:-1])])
    ) * 1000 + int(fraction.ljust(3, "0"))


def parse(path, total, shift):
    body = path.read_text(encoding="utf-8-sig").strip()
    if path.suffix.lower() == ".lrc":
        events = []
        for line in body.splitlines():
            stamps = re.findall(r"\[(\d+:\d{2}(?:\.\d{1,3})?)\]", line)
            for stamp in stamps:
                events.append((clock(stamp) + shift, line.rsplit("]", 1)[-1].strip()))
        events.sort()
        events.append((total, ""))
        return [
            dict(start=s, end=events[i + 1][0], text=text)
            for i, (s, text) in enumerate(events[:-1])
            if text
        ]
    if path.suffix.lower() == ".srt":
        result = []
        for block in re.split(r"\n\s*\n", body):
            match = re.fullmatch(r"(?:\d+\n)?([\d:,.]+)\s+-->\s+([\d:,.]+)\n(.+)", block, re.S)
            if not match:
                raise ValueError("Invalid SRT block")
            a, b, text = match.groups()
            result.append(dict(start=clock(a) + shift, end=clock(b) + shift, text=text))
        return result
    if shift:
        raise ValueError("Supply JSON in master time")
    return json.loads(body)


def cues(
    identifier: str,
    path: Path,
    language: str = "und",
    shift: int = 0,
    artist_text: Path | None = None,
    parent: str | None = None,
):
    """Import LRC, SRT or JSON. With --parent, pass a JSON patch keyed by line index."""
    src = asset(identifier, "music")
    total = src["streams"]["audio"]["ms"]
    if parent:
        old = json.loads(private_path("productions", "cues", parent + ".json").read_bytes())
        if fingerprint(old) != parent or old["hash"] != src["hash"] or shift or artist_text:
            raise ValueError("Use a matching parent and master-time corrections only")
        language = old["language"]
        rows = old["lines"]
        patch = json.loads(path.read_bytes())
        if not isinstance(patch, dict):
            raise ValueError("Supply indexed corrections")
        for key, fields in patch.items():
            if not key.isdigit() or int(key) >= len(rows) or not isinstance(fields, dict):
                raise ValueError("Invalid correction index")
            rows[int(key)].update(fields)
        source = "correction"
    else:
        rows = parse(path, total, shift)
        source = path.suffix.lower()
    if not rows or not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError("Expected timed lines")
    if artist_text:
        spellings = artist_text.read_text(encoding="utf-8-sig").splitlines()
        for row, value in zip(rows, spellings, strict=True):
            row["text"] = value
        source += "+artist"
    return save_cues(rows, src, language, source, parent, shift)


def save_cues(rows, src, language, source, parent=None, shift=0):
    total = src["streams"]["audio"]["ms"]
    items = [Cue.model_validate(row) for row in rows]
    ordered(items, 0, total)
    corrections = [
        i
        for i, c in enumerate(items)
        if c.uncertain
        or any(w.uncertain or any(s.uncertain for s in w.syllables) for w in c.words)
    ]
    data = dict(
        version=1,
        hash=src["hash"],
        language=language,
        source=source,
        parent=parent,
        shift=shift,
        lines=[c.model_dump() for c in items],
        review=corrections,
    )
    key = fingerprint(data)
    out = store_json(private_path("productions", "cues", key + ".json"), data)
    return dict(revision=key, path=out, review=corrections)
