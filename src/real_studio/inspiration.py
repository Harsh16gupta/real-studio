"""Resumable local reference intake and observational search."""

from collections import Counter
from pathlib import Path

from .catalog import asset, database, intake
from .contracts import Observation
from .media import digest
from .scenes import DETAILS, SCHEMA, scan, search
from .selects import bars, frame

BATCH = """CREATE TABLE IF NOT EXISTS inspiration(
 root TEXT, name TEXT, state TEXT DEFAULT 'queued', hash TEXT, id TEXT, error TEXT,
 PRIMARY KEY(root,name))"""


def inspire(folder: Path, retry: bool = False):
    """Import a reference tree. Retry only failed entries with --retry."""
    folder = folder.resolve(strict=True)
    if not folder.is_dir():
        raise ValueError("Expected a directory")
    root = str(folder)
    with database() as db:
        db.execute(BATCH)
        if not retry:
            db.executemany(
                "INSERT OR IGNORE INTO inspiration(root,name) VALUES (?,?)",
                (
                    (root, str(p.relative_to(folder)))
                    for p in sorted(folder.rglob("*"))
                    if p.is_file() and not p.is_symlink()
                ),
            )
        rows = list(db.execute("SELECT * FROM inspiration WHERE root=? ORDER BY name", (root,)))
        seen = {
            r["hash"]
            for r in db.execute(
                "SELECT hash FROM inspiration WHERE state IN ('verified','duplicate')"
            )
        }
    for row in rows:
        path = folder / row["name"]
        if retry and row["state"] != "failed":
            continue
        key = identifier = error = None
        try:
            if path.resolve() != path or not path.is_file():
                raise ValueError("Missing or linked file")
            key = digest(path)
            if key == row["hash"] and row["state"] in ("verified", "duplicate"):
                asset(row["id"])
                continue
            item = intake(path, "reference", str(path), copy=True)
            identifier = item["id"]
            if item["sha256"] != key:
                raise ValueError("File changed during intake")
            if "video" not in item["streams"]:
                state = "skipped"
            elif key in seen:
                state = "duplicate"
            else:
                scan(identifier)
                seen.add(key)
                state = "verified"
        except (OSError, ValueError) as exc:
            state, error = "failed", str(exc)
        with database() as db:
            db.execute(
                """UPDATE inspiration SET state=?, hash=?, id=?, error=?
                WHERE root=? AND name=?""",
                (state, key, identifier, error, root, row["name"]),
            )
    with database() as db:
        items = [
            dict(r)
            for r in db.execute("SELECT * FROM inspiration WHERE root=? ORDER BY name", (root,))
        ]
    return dict(counts=dict(Counter(i["state"] for i in items)), items=items)


def unindex(identifier: str):
    """Remove a reference from scene retrieval without deleting source media."""
    if asset(identifier, verify=False)["role"] != "reference":
        raise ValueError("Requires reference")
    with database() as db:
        db.execute(SCHEMA)
        db.execute(DETAILS)
        db.execute("DELETE FROM reference_detail WHERE id=?", (identifier,))
        count = db.execute("DELETE FROM scene WHERE id=?", (identifier,)).rowcount
    return dict(removed=count)


def techniques(query: str = "", at: int | None = None):
    """Find reference-only techniques, optionally at a time in source milliseconds."""
    results = []
    checked = {}
    with database() as db:
        db.execute(SCHEMA)
        db.execute(DETAILS)
        rows = list(
            db.execute("""SELECT scene.id,scene.start,end,motion,color,tags,preview,
            COALESCE(features,'') features FROM scene JOIN asset USING(id)
            LEFT JOIN reference_detail USING(id,start) WHERE role='reference'
            ORDER BY scene.id,scene.start""")
        )
    words = set(query.casefold().split())
    for row in rows:
        if at is not None and not row["start"] <= at < row["end"]:
            continue
        if row["id"] not in checked:
            try:
                checked[row["id"]] = asset(row["id"])
            except (ValueError, OSError):
                checked[row["id"]] = None
        src = checked[row["id"]]
        if not src:
            continue
        moving = row["motion"] > 0.025
        craft = " ".join(
            [
                "opening" if not row["start"] else "cut",
                "movement" if moving else "hold",
                row["color"],
                row["tags"],
            ]
        )
        descriptors = row["features"].split()
        if "audio" not in src["streams"]:
            descriptors.append("silent")
        if not words <= set(craft.casefold().split() + descriptors):
            continue
        observation = Observation(
            version=2,
            reference=src["id"],
            digest=src["hash"],
            start=row["start"],
            end=row["end"],
            craft=craft,
            interpretation="possible acceleration" if moving else "possible pause",
            adaptation="move a new horizon" if moving else "hold a title through the rest",
            confidence="low",
            scope="library",
        )
        observation.save()
        results.append(
            dict(
                id=observation.revision,
                observation=observation.model_dump(),
                preview=row["preview"],
                descriptors=descriptors,
                reason=sorted(words),
                missing=["OCR", "subject", "beat alignment"],
            )
        )
    return results


def research(query: str, duration: int):
    """Check tagged local footage for a continuous portrait take, in milliseconds."""
    if duration <= 0 or not query.strip():
        raise ValueError("Specify shot tags and positive duration")
    accepted = []
    rejected = []
    for row in search(query, limit=100):
        try:
            src = asset(row["id"], "footage")
            if row["end"] - row["start"] < duration:
                raise ValueError("Insufficient handle")
            if not row["motion"]:
                raise ValueError("No observed motion")
            if any(
                bars(frame(src, row["start"] + t, "scale=180:320"))
                for t in (0, duration // 2, max(0, duration - 100))
            ):
                raise ValueError("Possible bars or dark edges. Review crop")
            accepted.append(
                dict(
                    row,
                    digest=src["hash"],
                    origin=src["origin"],
                    attribution=src["attribution"],
                    evidence=src["evidence"],
                )
            )
        except (OSError, ValueError) as exc:
            rejected.append(dict(id=row["id"], reason=str(exc)))
    return dict(candidates=accepted, rejected=rejected, fallback="canvas", providers="offline")
