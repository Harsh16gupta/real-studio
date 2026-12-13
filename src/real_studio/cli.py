"""Local planning, intake, analysis, rendering and review commands."""

import json
import sqlite3
from functools import wraps
from importlib.resources import files
from pathlib import Path
from typing import Annotated

import typer

from . import pinterest
from .audio import moments
from .campaign import campaign
from .catalog import intake
from .collections import assemble
from .critique import critique, revise
from .cues import cues
from .delivery import package
from .direction import treatments
from .director import taste
from .drafts import produce
from .exports import deliver
from .hooks import hooks
from .inspiration import inspire, research, techniques, unindex
from .jobs import batch
from .picture import loop
from .plan import validate
from .preflight import preflight
from .render import render
from .scenes import scan, search
from .selects import select
from .server import studio_server
from .speech import transcribe
from .stock import stock
from .typeproof import typeproof
from .workspace import check_id, private_folder

app = typer.Typer(no_args_is_help=True, add_completion=False)
app.add_typer(pinterest.app, name="pinterest")


@app.callback()
def studio() -> None:
    """Plan, render and review private music reels on this machine."""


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
    try:
        if reel is not None:
            check_id(reel)
        folder = private_folder(song)
        sheets = [(folder / "song.md", "song.md")]
        if reel is not None:
            sheets.append((folder / "reels" / reel / "edit.md", "edit.md"))
        if any(path.resolve() != path for path, _ in sheets):
            raise ValueError("Use a private workspace without nested links.")
        for path, _ in sheets:
            if any((p / ".git").exists() for p in path.parents):
                raise ValueError("Use a workspace outside Git.")
        for path, template in sheets:
            _sheet(path, template, song, reel)
    except (OSError, RuntimeError, ValueError) as error:
        typer.echo(f"Cannot prepare production sheets. {error}", err=True)
        raise typer.Exit(1) from error


app.command()(preflight)


def register(command):
    @wraps(command)
    def invoke(*args, **kwargs):
        try:
            typer.echo(json.dumps(command(*args, **kwargs), ensure_ascii=False, default=str))
        except (OSError, sqlite3.Error, ValueError, RuntimeError) as exc:
            typer.echo(f"{command.__name__} failed. {exc}", err=True)
            raise typer.Exit(1) from exc

    app.command()(invoke)


register(intake)
register(select)
register(validate)
register(render)
register(scan)
register(search)
register(stock)
register(moments)
register(cues)
register(typeproof)
register(loop)
register(treatments)
register(batch)
register(package)
app.command("serve")(studio_server)
register(campaign)
register(transcribe)
register(hooks)
register(inspire)
register(techniques)
register(research)
register(taste)
register(produce)
register(critique)
register(revise)
register(deliver)
register(unindex)
register(assemble)
