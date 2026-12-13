"""Versioned editorial decisions. Frame numbers always derive from absolute times."""

import hashlib
import json
import os
from fractions import Fraction
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, Literal

from fontTools.ttLib import TTFont
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .catalog import asset
from .media import digest, run, tool
from .selects import geometry
from .workspace import private_path

Time = Annotated[int, Field(ge=0)]
Anchor = Annotated[float, Field(ge=0, le=1)]
Key = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Color = Annotated[str, Field(pattern=r"^#[a-fA-F0-9]{6}$")]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Span(Strict):
    start: Time
    end: Time

    @model_validator(mode="after")
    def duration(self):
        if self.end <= self.start:
            raise ValueError("end must follow start")
        return self


class Picture(Strict):
    end_x: Anchor | None = None
    end_y: Anchor | None = None
    exposure: Annotated[float, Field(ge=-0.3, le=0.3)] = 0
    transition: Literal["cut", "match", "wipeleft", "wiperight", "mask"] = "cut"
    handle: Annotated[int, Field(ge=0, le=2000)] = 0
    note: str = ""
    matte: str | None = None

    @model_validator(mode="after")
    def mask(self):
        if (self.transition == "mask") != bool(self.matte):
            raise ValueError("A mask transition requires a dedicated matte asset")
        return self


class Shot(Span):
    picture: Picture | None = None
    asset: str
    source: Time = 0
    x: Anchor = 0.5
    y: Anchor = 0.5
    wide: bool = False


class Line(Span):
    text: Annotated[
        str, Field(min_length=1, max_length=240, pattern=r"^[^{}\\\x00-\x09\x0b-\x1f]+$")
    ]
    font: str | None = None


class Style(Strict):
    font: str = "Instrument Serif"
    size: Annotated[int, Field(ge=16, le=240)] = 82
    y: Anchor = 0.40
    color: Color = "#F2EFE9"
    accent: Color = "#EAC283"
    motion: Literal["highlight", "reveal"] | None = None
    grade: Literal["midnight", "neutral"] = "midnight"


class Plan(Strict):
    version: Literal[1]
    parent: Key | None = None
    music: str
    offset: Time
    fps: Literal["24/1", "25/1", "30/1", "60/1", "24000/1001", "30000/1001"] = "30/1"
    profile: Literal["portrait"] = "portrait"
    shots: Annotated[list[Shot], Field(min_length=1, max_length=200)]
    lines: list[Line] = []
    style: Style = Style()
    locks: list[Literal["music", "offset", "shots", "lines", "fps", "style"]] = []

    def frame(self, ms):
        return round(ms * Fraction(self.fps) / 1000)

    @property
    def length(self):
        return self.shots[-1].end

    @model_validator(mode="after")
    def timeline(self):
        for name, items in [("shots", self.shots), ("lines", self.lines)]:
            cursor = 0
            for i, item in enumerate(items):
                if item.start < cursor or (name == "shots" and item.start != cursor):
                    raise ValueError(f"{name}.{i}.start gap or overlap")
                if item.end > self.length or self.frame(item.end) <= self.frame(item.start):
                    raise ValueError(f"{name}.{i}.end outside timeline or empty at output fps")
                cursor = item.end
        return self


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def store_json(path, data):
    """Atomically create a private immutable entry, tolerating identical concurrent writes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, mode="w") as tmp:
        json.dump(data, tmp, ensure_ascii=False, sort_keys=True, indent=2)
        tmp.flush()
        os.fsync(tmp.fileno())
        try:
            os.link(tmp.name, path)
        except FileExistsError:
            if json.loads(path.read_bytes()) != data:
                raise ValueError("Stored revision is corrupt") from None
    return path


def font_info(name, text):
    if not name or any(c in name for c in ",:{}\\\n\r"):
        raise ValueError("Invalid font family")
    family, path = (
        run(tool("fc-match"), "-f", "%{family}\\n%{file}", "--", name).decode().splitlines()
    )
    if name not in family.split(","):
        raise ValueError(f"Missing font {name}. Specify an installed family")
    with TTFont(path, fontNumber=0) as face:
        cmap = face.getBestCmap()
        missing = sorted(
            {ord(c) for c in text if c not in "\n\u200c\u200d" and ord(c) not in cmap}
        )
        if missing:
            raise ValueError(f"{name} missing glyph U+{missing[0]:04X}")
        return dict(path=path, sha256=digest(Path(path)), version=face["name"].getDebugName(5))


def snapshot(key):
    path = private_path("productions", "plans", key + ".json")
    data = json.loads(path.read_bytes())
    if fingerprint(data) != key:
        raise ValueError("Snapshot hash mismatch")
    return data


def resolve(plan, *, preview=False):
    data = plan.model_dump()
    if not plan.style.motion:
        data["style"].pop("motion")
    for i, shot in enumerate(plan.shots):
        if shot.picture is None:
            data["shots"][i].pop("picture")
        elif shot.picture.matte is None:
            data["shots"][i]["picture"].pop("matte")
    if plan.parent:
        prior = snapshot(plan.parent)["plan"]
        for k in prior["locks"]:
            if prior[k] != data[k] or k not in plan.locks:
                raise ValueError(f"Locked parent field {k}")
    music = asset(plan.music, "music", preview=preview)
    if plan.offset + plan.length > music["streams"]["audio"]["ms"]:
        raise ValueError("offset exceeds master range")
    sources = {plan.music: music}
    crops = []
    for i, s in enumerate(plan.shots):
        if s.asset not in sources:
            sources[s.asset] = asset(s.asset, "footage", preview=preview)
        if s.asset == plan.music:
            raise ValueError("shots require a separate footage record")
        video = sources[s.asset]["streams"]["video"]
        if s.source + s.end - s.start > video["ms"]:
            raise ValueError(f"shots.{i}.source exceeds video range")
        if s.picture and s.picture.matte:
            matte = asset(s.picture.matte, "footage")
            shape = matte["streams"]["video"]
            w, h = shape["width"], shape["height"]
            if shape["rotation"] % 180:
                w, h = h, w
            if w * 16 != h * 9 or shape["ms"] < s.picture.handle:
                raise ValueError(f"shots.{i} requires a full-length portrait matte")
            sources[s.picture.matte] = matte
        crops.append(geometry(video, s.x, s.y, s.wide))
    groups = {}
    for line in plan.lines:
        groups.setdefault(line.font or plan.style.font, []).append(line.text)
    fonts = {name: font_info(name, "".join(text)) for name, text in groups.items()}
    return dict(
        plan=data,
        hashes={k: v["hash"] for k, v in sources.items()},
        fonts=fonts,
        crops=crops,
        frames=plan.frame(plan.length),
    )


def validate(path: Path):
    """Resolve a private plan and print its immutable revision ID."""
    return save_plan(path, preview=False)


def save_plan(path, *, preview):
    result = resolve(Plan.model_validate_json(path.read_bytes()), preview=preview)
    revision = fingerprint(result)
    location = store_json(private_path("productions", "plans", revision + ".json"), result)
    return dict(revision=revision, snapshot=location, frames=result["frames"])
