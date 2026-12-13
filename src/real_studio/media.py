"""Bounded local media calls. Never echo tool logs or embedded metadata."""

import json
import shutil
import subprocess
from pathlib import Path

LOCAL = Path(__file__).resolve().parents[2] / ".tools/bin"


def tool(name: str, explicit: Path | None = None) -> str:
    local = LOCAL / name
    candidate = explicit or (local if local.is_file() else None)
    found = shutil.which(str(candidate.expanduser().absolute()) if candidate else name)
    if not found:
        raise ValueError(f"{name} unavailable. Supply an executable path.")
    return str(Path(found).absolute())


def run(*args, cwd=None, timeout=120) -> bytes:
    try:
        return subprocess.run(
            args,
            cwd=cwd,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            timeout=timeout,
            check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"{Path(args[0]).name} failed or timed out") from exc


def probe(path: Path, binary=None):
    return json.loads(
        run(
            binary or tool("ffprobe"),
            "-v",
            "error",
            *INPUT,
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            path.absolute(),
        )
    )


def digest(path: Path) -> str:
    import hashlib

    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


# Only self-contained media containers. No playlists, scripts or external resources.
INPUT = (
    "-protocol_whitelist",
    "file",
    "-format_whitelist",
    "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,wav,flac,mp3,ogg,aac,aiff,mpeg,mpegts",
)
