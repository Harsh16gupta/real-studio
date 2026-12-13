"""Durable sequential jobs. A process exit releases the worker lock automatically."""

import fcntl
import json
import resource
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

from .catalog import asset
from .media import digest, run, tool
from .plan import Plan, fingerprint, resolve, snapshot
from .render import cache_picture, render_resolved, subtitles
from .workspace import private_path


def replace(path, body):
    path.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        stage = Path(tmp) / "record"
        stage.write_text(json.dumps(body, indent=2))
        stage.replace(path)


def valid(row):
    try:
        return (
            row.get("status") == "done"
            and bool(row["files"])
            and all(digest(Path(k)) == v for k, v in row["files"].items())
        )
    except (OSError, ValueError, KeyError, TypeError):
        return False


def stage(key, name, execute, job, log):
    manifest = private_path("cache", "stages", key + ".json")
    try:
        row = json.loads(manifest.read_bytes())
    except (OSError, ValueError):
        row = {}
    if isinstance(row, dict) and row.get("key") == key and valid(row):
        job[name] = dict(row, reused=True)
        replace(log, job)
        return row
    start = time.monotonic()
    job[name] = dict(status="running", key=key)
    replace(log, job)
    try:
        paths = execute()
        row = dict(
            status="done",
            key=key,
            files={str(p): digest(p) for p in paths},
            elapsed=round(time.monotonic() - start, 4),
            child_peak_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        )
        replace(manifest, row)
        job[name] = dict(row, reused=False)
        replace(log, job)
        return row
    except (Exception, KeyboardInterrupt) as exc:
        job[name].update(status="cancelled" if isinstance(exc, KeyboardInterrupt) else "failed")
        replace(log, job)
        raise


def execute_job(revision, request):
    data = snapshot(revision)
    plan = Plan.model_validate(data["plan"])
    if resolve(plan, preview=request == "preview") != data:
        raise ValueError("Changed inputs require revalidation")
    versions = [run(tool(k), "-version").decode().split()[2] for k in ("ffmpeg", "ffprobe")]
    code = fingerprint([digest(p) for p in sorted(Path(__file__).parent.glob("*.py"))])
    log = private_path("productions", "jobs", fingerprint([revision, request]) + ".json")
    job = {"revision": revision, "request": request}

    def cached(name, settings, make):
        key = fingerprint([name, settings, versions, code])
        return stage(key, name, lambda: make(key), job, log)

    def decision(key, body):
        path = private_path("cache", "decisions", key + ".json")
        replace(path, body)
        return [path]

    picture = dict(
        shots=data["plan"]["shots"],
        crops=data["crops"],
        fps=plan.fps,
        hashes={k: v for k, v in data["hashes"].items() if k != plan.music},
        grade=plan.style.grade,
    )
    cached("picture", picture, lambda k: decision(k, picture))
    text = dict(ass=subtitles(plan), fonts=data["fonts"])
    cached("text", text, lambda k: decision(k, text))

    def analysis(key):
        from .audio import analyze

        path, _ = analyze(
            asset(plan.music, "music", verify=False, preview=request == "preview")
        )
        return [path]

    cached("analysis", data["hashes"][plan.music], analysis)

    def build_track(key):
        dest = private_path("cache", "picture", key + ".mkv")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as tmp:
            path = cache_picture(plan, data, Path(tmp), request == "final")
            path.with_suffix(".json").replace(dest.with_suffix(".json"))
            path.replace(dest)
        return [dest, dest.with_suffix(".json")]

    def output(key):
        result = render_resolved(revision, request == "final", track)
        return [
            result["directory"] / f
            for f in [*result["files"], "qa.json", "picture.json", "text.ass"]
        ]

    if request != "prepare":
        frames = cached("frames", [job["picture"]["key"], request], build_track)
        track = next(Path(k) for k in frames["files"] if k.endswith(".mkv"))
        cached(request, [revision, frames["key"], job["text"]["key"]], output)
    return dict(log=log, **job)


def batch(revisions: list[str], request: Literal["prepare", "preview", "final"] = "preview"):
    """Run or resume a set of jobs. Identical stages share verified artifacts."""
    path = private_path("cache", "worker.lock")
    path.parent.mkdir(exist_ok=True, parents=True)
    results = []
    with path.open("a") as worker:
        fcntl.flock(worker, fcntl.LOCK_EX)
        for revision in revisions:
            results.append(execute_job(revision, request))
    return results
