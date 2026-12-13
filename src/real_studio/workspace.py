"""Shared location for private song data."""

import os
import re
from pathlib import Path


def check_id(name: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", name):
        raise ValueError("Use a short lowercase ID, e.g. song-01.")


def private_path(*parts: str) -> Path:
    root = Path(os.getenv("REAL_STUDIO_HOME") or "~/Videos/Real Studio").expanduser()
    if not root.is_absolute():
        raise ValueError("REAL_STUDIO_HOME must be an absolute directory.")
    root = root.resolve()
    if any(Path(p).name != p or p in ("", ".", "..") for p in parts):
        raise ValueError("Invalid private path component")
    folder = root.joinpath(*parts)
    if folder.resolve() != folder or any(
        (p / ".git").exists() for p in (folder, *folder.parents)
    ):
        raise ValueError("Use a path outside Git without nested links.")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    return folder


def private_folder(song: str) -> Path:
    check_id(song)
    return private_path("productions", song)
