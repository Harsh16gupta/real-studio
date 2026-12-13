"""A private review matrix, independent of publication and scheduling."""

from datetime import date
from pathlib import Path

from pydantic import Field, TypeAdapter

from .plan import Key, Plan, Strict, fingerprint, resolve, snapshot, store_json
from .workspace import check_id, private_path


class Song(Strict):
    song: str
    title: str
    release: date
    revision: Key
    hook: str = Field(min_length=1)
    cover_hash: Key
    priority: int = Field(ge=0, le=100)
    editorial: str = ""
    artist_copy: str = ""
    agreement: str = ""
    approved_revision: Key | None = None
    cleared: bool = False
    repeat_reason: str = ""
    skip: bool = False


def matrix(songs):
    if len({s.song for s in songs}) != len(songs):
        raise ValueError("Song IDs must be unique")
    seen = {}
    groups = {"review": [], "repeats": [], "permissions": [], "unavailable": [], "skipped": []}
    rows = []
    for entry in sorted(songs, key=lambda s: (-s.priority, s.release, s.song)):
        check_id(entry.song)
        row = entry.model_dump(mode="json")
        row.update(official=False, duplicates=[], copy=entry.editorial)
        group = "skipped"
        if not entry.skip:
            try:
                data = snapshot(entry.revision)
                plan = Plan.model_validate(data["plan"])
                if resolve(plan) != data:
                    raise ValueError("Source changed")
            except (ValueError, OSError):
                group = "unavailable"
            else:
                row["master_hash"] = data["hashes"][plan.music]
                keys = [
                    ("hook", " ".join(entry.hook.casefold().split())),
                    ("cover", entry.cover_hash),
                ]
                keys.extend(("shot", data["hashes"][shot.asset]) for shot in plan.shots)
                approved = entry.cleared and entry.approved_revision == entry.revision
                group = "review" if approved else "permissions"
                row["official"] = bool(
                    approved and entry.agreement.strip() and entry.artist_copy.strip()
                )
                if row["official"]:
                    row["copy"] = entry.artist_copy
                for key in dict.fromkeys(keys):
                    if key in seen:
                        row["duplicates"].append(dict(kind=key[0], prior=seen[key]))
                    if approved:
                        seen.setdefault(key, entry.song)
                if approved and row["duplicates"] and not entry.repeat_reason.strip():
                    group = "repeats"
        groups[group].append(entry.song)
        rows.append(dict(row, queue=group))
    return dict(version=1, rows=rows, groups=groups)


def campaign(path: Path):
    """Rank preferred revisions from a private JSON array. No publishing or rendering."""
    songs = TypeAdapter(list[Song]).validate_json(path.read_bytes())
    data = matrix(songs)
    key = fingerprint(data)
    out = store_json(private_path("productions", "campaigns", key + ".json"), data)
    return dict(matrix=out, groups=data["groups"])
