"""Content-addressed V2 handoffs. Audio ranges are half-open source samples."""

from typing import Literal

from pydantic import ConfigDict, PositiveInt

from .plan import Key, Span, Strict, fingerprint, store_json
from .workspace import private_path


class Record(Strict):
    model_config = ConfigDict(frozen=True)
    version: Literal[2]
    engine: str = "local-1"

    @property
    def revision(self):
        return fingerprint([type(self).__name__, self.model_dump(mode="json")])

    def save(self):
        return store_json(
            private_path("productions", "v2", type(self).__name__, self.revision + ".json"),
            self.model_dump(mode="json"),
        )


class SongMap(Record):
    master: str
    digest: Key
    rate: PositiveInt
    samples: PositiveInt
    analysis: str


class Hook(Record, Span):
    song: Key
    mode: Literal["owner", "automatic"]
    reason: str
    occurrence: str | None = None
    alternatives: tuple[str, ...] = ()

    def verify(self, song):
        if self.song != song.revision or self.end > song.samples:
            raise ValueError("Stale song revision or hook outside master")


class Observation(Record, Span):
    reference: str
    digest: Key
    craft: str
    interpretation: str
    adaptation: str
    confidence: Literal["low", "medium", "high"]
    scope: str


class Brief(Record):
    hook: Key
    variation: str
    premise: str
    opening: str
    turn: str
    ending: str
    type_intent: str
    shot: str | None = None
    inspiration: tuple[Key, ...] = ()
    fallback: str = "canvas"


class Scene(Record):
    design: Key | None = None
    hook: Key
    brief: Key
    source: str | None = None
    profile: Literal["preview", "master"] = "preview"


class Review(Record):
    scene: Key
    artifact: Key
    findings: tuple[str, ...]
    modalities: tuple[str, ...]
    technical: bool
    creative: Literal["pending", "revise", "accepted"] = "pending"
    rights: Literal["pending", "verified"] = "pending"


def verify_pair(song, hook, pair):
    hook.verify(song)
    for brief, scene in pair:
        if (
            brief.hook != hook.revision
            or scene.hook != hook.revision
            or scene.brief != brief.revision
            or bool(brief.shot) != bool(scene.source)
        ):
            raise ValueError("Stale or incompatible scene")
    if (
        len(pair) != 2
        or len({b.variation for b, _ in pair}) != 2
        or len({b.premise for b, _ in pair}) != 2
        or {bool(s.source) for _, s in pair} != {False, True}
    ):
        raise ValueError("Require distinct canvas and footage interpretations")
