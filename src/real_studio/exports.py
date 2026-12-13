"""Private V2 export, gated by exact reviewed inputs and source permissions."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile

from pydantic import Field, StrictBool

from .catalog import asset
from .critique import load_draft
from .delivery import audit_zip, inspect_media
from .drafts import render_draft
from .hooks import audition
from .media import digest, run, tool
from .plan import Key, Strict, store_json
from .render import verify_profile
from .workspace import private_path


class Signoff(Strict):
    reviewer: str = Field(min_length=1)
    manifest: Key
    listening: StrictBool
    phone: StrictBool
    creative: StrictBool
    rights: StrictBool
    caption: str = Field(min_length=1, max_length=2000)


def deliver(collection: str, review: Path):
    """Package all approved takes. Review JSON maps variation names to sign-offs."""
    decisions = json.loads(review.read_bytes())
    if not isinstance(decisions, dict) or not decisions:
        raise ValueError("Provide a review for each selected variation")
    dest = private_path("productions", "v2", "packages", uuid4().hex + ".zip")
    dest.parent.mkdir(parents=True, exist_ok=True)
    files = {}
    reports = {}
    locked = None
    with TemporaryDirectory(dir=dest.parent) as tmp:
        root = Path(tmp)
        for name, decision in decisions.items():
            sign = Signoff.model_validate(decision)
            path, record, song, hook, brief = load_draft(collection, name)
            if (
                not sign.reviewer.strip()
                or not all((sign.listening, sign.phone, sign.creative, sign.rights))
                or sign.manifest != digest(path.parent / "manifest.json")
            ):
                raise ValueError("Missing or stale review")
            if locked is not None and locked != hook.revision:
                raise ValueError("Different music locks")
            locked = hook.revision
            sources = [asset(song.master, "music")]
            if record["source"]:
                sources.append(asset(record["source"]["id"], "footage"))
                if second := record["source"].get("response"):
                    sources.append(asset(second["id"], "footage"))
                if track := record["source"].get("track"):
                    sources.append(asset(track["matte"], "footage"))
            if any(not s["evidence"].strip() for s in sources):
                raise ValueError("Missing source evidence")
            folder = root / name
            _, new = render_draft(
                folder,
                song,
                hook,
                brief,
                record["source"],
                audition(song, hook),
                record["words"],
                final=True,
            )
            for key in (
                "audio",
                "aac",
                "hook",
                "font",
                "renderer",
                "lettering",
                "frames",
                "seed",
            ):
                if new[key] != record[key]:
                    raise ValueError(f"Review changed {key} before delivery")
            if not brief.shot and digest(folder / "paper.png") != digest(
                path.parent / "paper.png"
            ):
                raise ValueError("Changed canvas")
            music = folder / "music.mp4"
            silent = folder / "silent.mp4"
            run(
                tool("ffmpeg"),
                "-v",
                "error",
                "-i",
                music,
                "-map",
                "0:v:0",
                "-c:v",
                "copy",
                "-movflags",
                "+faststart",
                silent,
            )
            qa = [
                verify_profile(p, "30/1", new["frames"], True, p == silent)
                for p in (music, silent)
            ]
            if qa[0]["picture"] != qa[1]["picture"]:
                raise ValueError("Silent remux mismatch")
            stats = inspect_media(music)
            if stats["silent"] or stats["clipping_risk"]:
                raise ValueError("Review audio levels")
            credits = [
                {k: s[k] for k in ("id", "role", "origin", "attribution")} for s in sources
            ]
            reports[name] = dict(
                files=qa,
                levels=stats,
                credits=credits,
                start=hook.start,
                end=hook.end,
                rate=song.rate,
                preview=record["video"],
                review=sign.model_dump(),
                publication="not authorized",
            )
            for i, fraction in enumerate((0.22, 0.64), 1):
                cover = folder / f"cover-{i}.png"
                run(
                    tool("ffmpeg"),
                    "-v",
                    "error",
                    "-ss",
                    str(fraction * new["frames"] / 30),
                    "-i",
                    music,
                    "-frames:v",
                    "1",
                    cover,
                )
                files[f"{name}/{cover.name}"] = cover
            for p in (music, silent):
                files[f"{name}/{p.name}"] = p
        files["delivery.json"] = store_json(root / "delivery.json", reports)
        archive = root / "collection.zip"
        with ZipFile(archive, "w") as z:
            for name, p in files.items():
                z.write(p, name)
            z.writestr("checksums.json", json.dumps({n: digest(p) for n, p in files.items()}))
        audit_zip(archive)
        archive.rename(dest)
    return dict(archive=dest, sha256=digest(dest))
