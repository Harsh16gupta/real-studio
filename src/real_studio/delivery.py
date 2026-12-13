"""Assemble a private review archive, without publication or approval side effects."""

import hashlib
import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile

from .catalog import asset
from .media import digest, run, tool
from .picture import loop
from .plan import Plan, resolve, snapshot
from .render import verify
from .typeproof import placement
from .workspace import private_path


def inspect_media(path):
    try:
        logs = subprocess.run(
            [
                tool("ffmpeg"),
                "-nostdin",
                "-hide_banner",
                "-nostats",
                "-xerror",
                "-i",
                path,
                "-vf",
                "blackdetect=d=0.2,freezedetect=d=0.5",
                "-af",
                "ebur128=peak=true:framelog=verbose,volumedetect",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            timeout=1800,
            check=True,
        ).stderr.decode(errors="replace")
    except subprocess.SubprocessError as exc:
        raise ValueError("Cannot analyze master") from exc
    loud = re.findall(r"\bI:\s+(-?[\d.]+) LUFS", logs)
    peak = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", logs)
    if not loud or not peak:
        raise ValueError("Missing loudness report")
    return dict(
        lufs=float(loud[-1]),
        true_peak_db=peak[-1],
        clipping_risk=float(peak[-1]) >= 0,
        silent=float(peak[-1]) <= -80,
        check_spans=re.findall(
            r"(?:black_start|black_end|freeze_start|freeze_end):\s*[\d.]+", logs
        ),
    )


def audit_zip(path):
    with ZipFile(path) as archive:
        checks = json.loads(archive.read("checksums.json"))
        if set(archive.namelist()) != set(checks) | {"checksums.json"}:
            raise ValueError("Archive file list mismatch")
        for name, expected in checks.items():
            with archive.open(name) as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                    raise ValueError("Archive checksum mismatch")


def package(revision: str, preview: str, master: str, review: Path):
    """Verify two run IDs against one revision and add private editorial notes."""
    data = snapshot(revision)
    plan = Plan.model_validate(data["plan"])
    if resolve(plan) != data:
        raise ValueError("Recheck original permissions, media and fonts")
    notes = review.read_text()
    files = {}
    results = {}
    for name, run_id in [
        ("preview.mp4", preview),
        ("music.mp4", master),
        ("silent.mp4", master),
    ]:
        root = private_path("productions", "renders", revision, run_id)
        qa = json.loads((root / "qa.json").read_bytes())
        path = private_path("productions", "renders", revision, run_id, name)
        if qa.get("revision") != revision or qa.get("offset") != plan.offset:
            raise ValueError("Revision or offset mismatch")
        result = verify(path, plan, run_id == master, name == "silent.mp4")
        if result != qa["files"].get(name):
            raise ValueError("Output differs from render QA")
        results[name] = result
        files[name] = path
    if results["music.mp4"]["picture"] != results["silent.mp4"]["picture"]:
        raise ValueError("Silent picture mismatch")
    report = inspect_media(files["music.mp4"])
    report.update(
        revision=revision,
        offset=plan.offset,
        files=results,
        unsafe_lines=placement(plan, data),
        phone_review="pending",
        creative_approval="pending",
        publication="not authorized",
    )
    credits = []
    for ident in data["hashes"]:
        src = asset(ident, verify=False)
        credits.append({k: src[k] for k in ("id", "role", "origin", "attribution", "evidence")})
    report["missing_credits"] = [c["id"] for c in credits if not c["attribution"]]
    report["missing_evidence"] = [c["id"] for c in credits if not c["evidence"]]
    files["loop.mp4"] = loop(revision, preview)["loop"]
    dest = private_path("productions", "packages", revision, uuid4().hex + ".zip")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        directory = Path(tmp)
        for i, t in enumerate((0.15, 0.51, 0.82)):
            name = f"cover-{i + 1}.png"
            path = directory / name
            run(
                tool("ffmpeg"),
                "-v",
                "error",
                "-ss",
                str(plan.length * t / 1000),
                "-i",
                files["music.mp4"],
                "-frames:v",
                "1",
                path,
            )
            files[name] = path
        for name, body in [
            ("review.md", notes),
            ("qa.json", json.dumps(report, indent=2)),
            ("credits.json", json.dumps(credits, ensure_ascii=False, indent=2)),
            ("draft.txt", "A moment from the song.\n#Music #Reels\n"),
        ]:
            files[name] = directory / name
            files[name].write_text(body)
        archive = directory / "delivery.zip"
        with ZipFile(archive, "w") as z:
            for name, path in files.items():
                z.write(path, name)
            z.writestr("checksums.json", json.dumps({n: digest(p) for n, p in files.items()}))
        audit_zip(archive)
        archive.rename(dest)
    return dict(archive=dest, report=report)
