"""Authenticated owner review routes. Never accept a client path or expose a server path."""

import json
import re
from pathlib import Path
from threading import Lock
from uuid import uuid4

from flask import abort, request, send_file
from pydantic import Field

from .audio import moments
from .catalog import asset, database
from .critique import load_draft
from .drafts import produce
from .jobs import batch, replace
from .pinterest import normalize
from .plan import Line, Strict, Time, save_plan, store_json
from .speech import transcribe
from .workspace import check_id, private_path


class Audition(Strict):
    music: str
    duration: Time | None = None
    start: Time | None = None
    end: Time | None = None


class Generate(Strict):
    music: str
    token: str = Field(pattern="^[a-f0-9-]{36}$")
    start: Time | None = None
    end: Time | None = None


class Draft(Strict):
    parent: str | None = None
    music: str
    footage: str
    start: Time
    end: Time
    source: Time = 0
    lines: list[Line] = Field(max_length=100)
    font: str = Field(min_length=1, max_length=100)
    size: int
    y: float
    note: str = Field(max_length=1000)


def attach(app):
    from flask import send_from_directory

    lock = Lock()

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/library")
    def library():
        with database() as db:
            rows = db.execute("""SELECT id,role,attribution,label,streams FROM asset
              JOIN content USING(hash) LEFT JOIN browser_upload ON asset_id=asset.id
              WHERE (approved=1 OR asset_id IS NOT NULL) AND role IN ('music','footage')
              ORDER BY asset.rowid DESC""")
            return [
                dict(
                    id=r["id"],
                    role=r["role"],
                    label=r["label"] or r["attribution"],
                    duration=json.loads(r["streams"])[
                        "audio" if r["role"] == "music" else "video"
                    ]["ms"],
                )
                for r in rows
            ]

    def collection_history(music):
        if not re.fullmatch("[a-f0-9]{32}", music):
            abort(400)
        path = private_path("productions", "v2", "history", music + ".json")
        return path, json.loads(path.read_bytes()) if path.exists() else []

    @app.get("/collections/<music>")
    def collections(music):
        return collection_history(music)[1]

    @app.post("/collections")
    def generate():
        data = Generate.model_validate_json(request.get_data())
        with lock:
            path, rows = collection_history(data.music)
            for row in rows:
                if row["request"] == data.token:
                    if row["selection"] != [data.start, data.end]:
                        abort(409)
                    return row
            music = asset(data.music, "music", preview=True)
            rate = int(music["streams"]["audio"]["sample_rate"])
            bounds = [
                round(t * rate / 1000) if t is not None else None
                for t in (data.start, data.end)
            ]
            result = produce(data.music, *bounds)
            folder = result["folder"]
            info = json.loads((folder / "collection.json").read_bytes())
            row = dict(
                request=data.token,
                selection=[data.start, data.end],
                collection=folder.name,
                variations=[p.parent.name for p in result["drafts"]],
                start=info["hook"]["start"] / rate,
                end=info["hook"]["end"] / rate,
            )
            replace(path, [row, *rows])
            return row

    @app.get("/collections/<music>/<uid>/<variation>")
    def play_collection(music, uid, variation):
        if not any(
            r["collection"] == uid and variation in r["variations"]
            for r in collection_history(music)[1]
        ):
            abort(404)
        path, _, song, _, _ = load_draft(uid, variation)
        if song.master != music:
            abort(404)
        return send_file(
            path,
            conditional=True,
            as_attachment="download" in request.args,
            download_name=f"{variation}-{uid[:8]}.mp4",
        )

    @app.get("/references/<song>")
    def references(song):
        check_id(song)
        folder = private_path("productions", song, "inspiration")
        rows = []
        for p in sorted(folder.glob("pin-*.json")):
            if not p.is_symlink():
                r = json.loads(p.read_bytes())
                rows.append(dict(url=normalize(r["url"]), note=r["note"]))
        return rows

    @app.post("/auditions")
    def auditions():
        data = Audition.model_validate_json(request.get_data())
        with lock:
            result = moments(data.music, data.duration, data.start, data.end)
        energy = json.loads(result.pop("map").read_bytes())["features"]["energy"]
        step = max(1, len(energy) // 320)
        result["wave"] = [max(energy[i : i + step]) for i in range(0, len(energy), step)]
        for row in result["candidates"]:
            row["audition"] = row["audition"].stem
        return result

    @app.post("/suggest")
    def suggest():
        data = Audition.model_validate_json(request.get_data())
        if data.start is None or data.end is None or not 0 < data.end - data.start <= 90000:
            abort(400)
        with lock:
            result = transcribe(data.music, data.start, data.end)
        track = json.loads(result["path"].read_bytes())
        return dict(
            language=track["language"],
            lines=[
                dict(start=r["start"] - data.start, end=r["end"] - data.start, text=r["text"])
                for r in track["lines"]
            ],
        )

    @app.get("/listen/<uid>")
    def listen(uid):
        if not re.fullmatch("[a-f0-9]{64}", uid):
            abort(404)
        path = private_path("cache", "auditions", uid + ".wav")
        if not path.is_file():
            abort(404)
        return send_file(path, conditional=True)

    def history(music):
        if not re.fullmatch("[a-f0-9]{32}", music):
            abort(400)
        p = private_path("productions", "review", music + ".json")
        return p, json.loads(p.read_bytes()) if p.exists() else []

    @app.get("/drafts/<music>")
    def drafts(music):
        return history(music)[1]

    @app.post("/drafts")
    def draft():
        entry = Draft.model_validate_json(request.get_data())
        with lock:
            target, rows = history(entry.music)
            if (rows[0]["revision"] if rows else None) != entry.parent:
                abort(409)
            plan = dict(
                version=1,
                parent=entry.parent,
                music=entry.music,
                offset=entry.start,
                shots=[
                    dict(
                        asset=entry.footage,
                        source=entry.source,
                        start=0,
                        end=entry.end - entry.start,
                    )
                ],
                lines=[v.model_dump() for v in entry.lines],
                style=dict(font=entry.font, size=entry.size, y=entry.y),
                locks=["music"],
            )
            path = private_path("productions", "review", "inputs", uuid4().hex + ".json")
            rev = save_plan(store_json(path, plan), preview=True)["revision"]
            if entry.parent == rev:
                abort(409)
            result = batch([rev])[0]["preview"]
            run_id = next(
                Path(k).parent.name for k in result["files"] if k.endswith("preview.mp4")
            )
            row = dict(entry.model_dump(), revision=rev, run=run_id)
            replace(target, [row, *rows])
            return row

    @app.get("/watch/<music>/<revision>")
    def watch(music, revision):
        row = next((r for r in history(music)[1] if r["revision"] == revision), None)
        if not row:
            abort(404)
        path = private_path("productions", "renders", revision, row["run"], "preview.mp4")
        return send_file(
            path,
            conditional=True,
            as_attachment="download" in request.args,
            download_name="draft-" + revision[:8] + ".mp4",
        )
