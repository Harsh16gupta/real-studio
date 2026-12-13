"""Build a review order from existing takes without changing the music or filling quotas."""

from pathlib import Path
from typing import Literal

from pydantic import Field, PositiveInt, model_validator

from .contracts import Hook, Record
from .critique import load_draft, read_record
from .plan import Key, Strict, fingerprint


class Allocation(Strict):
    hook: Key
    count: PositiveInt
    reason: str = ""


class Take(Strict):
    collection: str = Field(pattern="^[a-f0-9]{32}$")
    variation: Literal["eclipse", "passage"]
    rejected: bool = False
    reuse_reason: str = ""


class Request(Strict):
    version: Literal[2]
    allocations: list[Allocation] = Field(min_length=1)
    candidates: list[Take]

    @model_validator(mode="after")
    def check(self):
        if len({a.hook for a in self.allocations}) != len(self.allocations):
            raise ValueError("Combine counts on the same hook")
        if any(not a.reason.strip() for a in self.allocations[1:]):
            raise ValueError("Give a reason for each additional hook")
        return self


class Item(Record):
    artifact: Key
    hook: Key
    start: int
    end: int
    scene: Key
    collection: str
    variation: str
    premise: str
    reuse_reason: str


class Order(Record):
    song: Key
    request: Key
    items: tuple[Item, ...]
    gaps: tuple[tuple[Key, int], ...]
    skipped: tuple[tuple[str, str, str], ...]


def normalized(text):
    return " ".join("".join(c for c in text.casefold() if c.isalnum() or c.isspace()).split())


def allocate(request, resolve=load_draft):

    hooks = [read_record(Hook, a.hook) for a in request.allocations]
    if len({h.song for h in hooks}) != 1:
        raise ValueError("All selections must share a song map")
    resolved = {}
    entries = []
    skips = []
    gaps = []
    premises = set()
    pictures = set()
    videos = set()
    for allocation, lock in zip(request.allocations, hooks, strict=True):
        remaining = allocation.count
        for take in request.candidates:
            if not remaining:
                break
            if take.rejected:
                continue
            key = (take.collection, take.variation)
            if key not in resolved:
                resolved[key] = resolve(*key)
            _, record, song, hook, brief = resolved[key]
            if hook.revision != allocation.hook:
                continue
            lock.verify(song)
            premise = normalized(brief.premise)
            shot = record["source"]
            hero = shot["digest"] if shot else None
            if not premise or premise in premises or record["video"] in videos:
                reason = "duplicate premise or artifact"
            elif hero and hero in pictures and not take.reuse_reason.strip():
                reason = "hero reuse needs direction"
            else:
                entries.append(
                    Item(
                        version=2,
                        artifact=record["video"],
                        hook=hook.revision,
                        start=lock.start,
                        end=lock.end,
                        scene=record["scene"],
                        collection=take.collection,
                        variation=take.variation,
                        premise=brief.premise,
                        reuse_reason=take.reuse_reason,
                    )
                )
                premises.add(premise)
                videos.add(record["video"])
                if hero:
                    pictures.add(hero)
                remaining -= 1
                continue
            skips.append((take.collection, take.variation, reason))
        if remaining:
            gaps.append((allocation.hook, remaining))
    return Order(
        version=2,
        song=hooks[0].song,
        request=fingerprint(request.model_dump()),
        items=tuple(entries),
        gaps=tuple(gaps),
        skipped=tuple(skips),
    )


def assemble(request: Path):
    """Select unique private takes for an explicit hook allocation in priority order."""
    spec = Request.model_validate_json(request.read_bytes())
    order = allocate(spec)
    return dict(
        path=order.save(), selected=len(order.items), gaps=order.gaps, skipped=order.skipped
    )
