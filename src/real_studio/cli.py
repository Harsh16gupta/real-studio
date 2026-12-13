"""Create private production sheets without modifying media or prior decisions."""

import os
import re
from importlib.resources import files
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(no_args_is_help=True, add_completion=False)


@app.callback()
def studio() -> None:
    """Plan music reels on this machine."""


def _sheet(path: Path, template: str, song: str, reel: str | None) -> None:
    body = files("real_studio").joinpath("templates", template).read_text(encoding="utf-8")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8") as handle:
            handle.write(body.format(song=song, reel=reel))
    except FileExistsError:
        if not path.is_file() or path.is_symlink():
            raise
        typer.echo(f"Kept {path}")
    else:
        typer.echo(f"Created {path}")


@app.command()
def start(
    song: Annotated[str, typer.Argument(help="Song ID, for example sirhaana-002")],
    reel: Annotated[str | None, typer.Option(help="Create a separate reel sheet too")] = None,
) -> None:
    """Start or resume a song. Existing sheets are never overwritten."""
    for name in (song, reel):
        if name is None:
            continue
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", name):
            raise typer.BadParameter("Use a short lowercase ID, e.g. song-01.")
    try:
        root = Path(os.getenv("REAL_STUDIO_HOME") or "~/Videos/Real Studio").expanduser()
        if not root.is_absolute():
            raise typer.BadParameter("REAL_STUDIO_HOME must be an absolute directory.")
        root = root.resolve()
        folder = root / "productions" / song
        sheets = [(folder / "song.md", "song.md")]
        if reel:
            sheets.append((folder / "reels" / reel / "edit.md", "edit.md"))
        for path, _ in sheets:
            if path.resolve() != path or any((p / ".git").exists() for p in path.parents):
                raise typer.BadParameter("Use a path outside Git without nested links.")
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        for path, template in sheets:
            _sheet(path, template, song, reel)
    except (OSError, RuntimeError) as error:
        typer.echo(f"Cannot prepare production sheets. {error}", err=True)
        raise typer.Exit(1) from error
