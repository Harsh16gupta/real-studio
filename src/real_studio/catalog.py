"""Keep content identity separate from permissions for each source."""

import json
import os
import shutil
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal
from uuid import uuid4

from .media import INPUT, digest, probe, run, tool
from .workspace import private_path

Role = Literal["reference", "music", "footage"]


@contextmanager
def database():
    path = private_path("database", "studio.sqlite3")
    path.parent.mkdir(mode=0o700, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute(
                "CREATE TABLE IF NOT EXISTS content(hash TEXT PRIMARY KEY, streams TEXT)"
            )
            db.execute("""CREATE TABLE IF NOT EXISTS asset(
              id TEXT PRIMARY KEY, hash TEXT REFERENCES content(hash), path TEXT,
              role TEXT, origin TEXT, attribution TEXT, evidence TEXT, approved INTEGER,
              UNIQUE(hash,path,role,origin,attribution,evidence,approved))""")
            db.execute("""CREATE TABLE IF NOT EXISTS browser_upload(
              asset_id TEXT PRIMARY KEY REFERENCES asset(id), label TEXT NOT NULL)""")
            yield db
    finally:
        db.close()


def metadata(path):
    data = probe(path)
    streams = {}
    for stream in data["streams"]:
        kind = stream["codec_type"]
        if (
            kind not in ("audio", "video")
            or kind in streams
            or stream["disposition"].get("attached_pic")
        ):
            continue
        raw = stream.get("duration", data["format"].get("duration", 0))
        item = {
            k: stream[k]
            for k in (
                "index",
                "codec_name",
                "width",
                "height",
                "sample_rate",
                "channels",
                "avg_frame_rate",
                "sample_aspect_ratio",
                "color_space",
                "color_transfer",
                "color_primaries",
                "color_range",
                "pix_fmt",
            )
            if k in stream
        }
        item["ms"] = round(float(raw) * 1000)
        if item["ms"] <= 0:
            raise ValueError("Missing stream duration")
        item["rotation"] = next(
            (s["rotation"] for s in stream.get("side_data_list", []) if "rotation" in s), 0
        )
        streams[kind] = item
    if not streams:
        raise ValueError("No playable media")
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-xerror",
        *INPUT,
        "-i",
        path,
        "-map",
        "0:V?",
        "-map",
        "0:a?",
        "-f",
        "null",
        "-",
        timeout=1800,
    )
    return streams


def managed(path, key):
    dest = private_path("library", "originals", key)
    dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with TemporaryDirectory(dir=dest.parent) as scratch:
        copy = Path(scratch) / "copy"
        shutil.copyfile(path, copy)
        if digest(copy) != key:
            raise ValueError("Managed copy did not verify")
        try:
            os.link(copy, dest)
        except FileExistsError:
            if dest.is_symlink() or digest(dest) != key:
                raise ValueError("Existing managed copy is damaged") from None
    return dest


def asset(identifier, role=None, verify=True, *, preview=False):
    with database() as db:
        row = db.execute(
            """SELECT asset.*, streams, browser_upload.asset_id AS uploaded
            FROM asset JOIN content USING(hash)
            LEFT JOIN browser_upload ON asset_id=asset.id WHERE asset.id=?""",
            (identifier,),
        ).fetchone()
    if not row:
        raise ValueError("Unknown asset")
    result = dict(row)
    uploaded = result.pop("uploaded")
    private_preview = preview and uploaded and role in ("music", "footage")
    if role and (row["role"] != role or not (row["approved"] or private_preview)):
        raise ValueError(f"Requires approved {role} with separate evidence")
    if verify and digest(Path(row["path"])) != row["hash"]:
        raise ValueError("Source has changed. Import a new version")
    result["streams"] = json.loads(row["streams"])
    return result


def intake(
    path: Path,
    role: Role,
    origin: str,
    attribution: str = "",
    evidence: str = "",
    approved: bool = False,
    copy: bool = False,
):
    """Index a local file. Approval applies only to this exact source record."""
    if not origin.strip() or role not in ("music", "footage", "reference"):
        raise ValueError("Specify role and origin")
    if approved and (role == "reference" or not evidence.strip()):
        raise ValueError("Approval requires permission evidence and a production role")
    path = path.resolve(strict=True)
    if not path.is_file():
        raise ValueError("Expected a regular file")
    before = path.stat()
    key = digest(path)
    # A verified reference with identical bytes needs no second full decode.
    cached = None
    if role == "reference":
        with database() as db:
            cached = db.execute("SELECT streams FROM content WHERE hash=?", (key,)).fetchone()
    streams = json.loads(cached[0]) if cached else metadata(path)
    after = path.stat()
    if (before.st_ino, before.st_size, before.st_ctime_ns) != (
        after.st_ino,
        after.st_size,
        after.st_ctime_ns,
    ):
        raise ValueError("File changed during import")
    if role != "reference" and ("audio" if role == "music" else "video") not in streams:
        raise ValueError("Missing required stream")
    if copy:
        path = managed(path, key)
    fields = (key, str(path), role, origin, attribution, evidence, int(approved))
    with database() as db:
        db.execute("INSERT OR IGNORE INTO content VALUES(?,?)", (key, json.dumps(streams)))
        cursor = db.execute(
            "INSERT OR IGNORE INTO asset VALUES(?,?,?,?,?,?,?,?)", (uuid4().hex, *fields)
        )
        identifier = db.execute(
            """SELECT id FROM asset WHERE
            (hash,path,role,origin,attribution,evidence,approved)=(?,?,?,?,?,?,?)""",
            fields,
        ).fetchone()[0]
    return dict(
        id=identifier,
        sha256=key,
        streams=streams,
        role=role,
        approved=approved,
        missing_evidence=not evidence.strip(),
        managed=copy,
        created=bool(cursor.rowcount),
    )


def record_usage(key, start, end, revision):
    with database() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS usage(
            hash TEXT, start INTEGER, end INTEGER, revision TEXT,
            PRIMARY KEY(hash,start,end,revision))""")
        db.execute("INSERT OR IGNORE INTO usage VALUES (?,?,?,?)", (key, start, end, revision))
