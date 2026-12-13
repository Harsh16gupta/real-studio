"""Separate user-authored bookmarks from transient Pinterest API reads."""

import hashlib
import json
import os
import re
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from typing import Annotated
from urllib.parse import urlencode, urlsplit

import typer

from .workspace import private_folder

app = typer.Typer(no_args_is_help=True, help="Pinterest inspiration, separate from footage.")


def _text(value: str) -> str:
    return " ".join("".join(c if c.isprintable() else " " for c in value).split())


def normalize(link: str) -> str:
    """Never follow short links or store query strings and sharing parameters."""
    if any(c.isspace() or not c.isprintable() for c in link):
        raise ValueError("Unexpected whitespace in link.")
    url = urlsplit(link)
    path = url.path.rstrip("/")
    if url.scheme == "https":
        if url.netloc.lower() == "pin.it" and re.fullmatch(r"/[A-Za-z0-9_-]{1,96}", path):
            return f"https://pin.it{path}"
        if re.fullmatch(r"(?:[a-z]{2,3}\.)?pinterest\.(?:com|in|co\.uk)", url.netloc.lower()):
            if re.fullmatch(r"/pin/(?:[\w-]+--)?[0-9]{1,32}", path):
                return (
                    f"https://www.pinterest.com/pin/{path.rsplit('/', 1)[1].split('--')[-1]}/"
                )
            if re.fullmatch(r"/[\w-]+/[\w%-]+", path) and not path.startswith("/pin/"):
                return f"https://www.pinterest.com{path}/"
    raise ValueError("Use an HTTPS Pinterest Pin, board or pin.it share link.")


def _bookmarks(song: str) -> Path:
    folder = private_folder(song)
    refs = folder / "inspiration"
    if refs.is_symlink() or (refs / ".git").exists():
        raise ValueError("Use a private inspiration directory outside Git without links.")
    return refs


@app.command()
def add(song: str, links: list[str], note: Annotated[str, typer.Option()] = "") -> None:
    """Save links you supply and your own note offline. No scraping or media downloads."""
    try:
        urls = list(dict.fromkeys(normalize(link) for link in links))
        refs = _bookmarks(song)
        refs.mkdir(parents=True, mode=0o700, exist_ok=True)
        for url in urls:
            key = hashlib.sha256(url.encode()).hexdigest()
            file = refs / f"pin-{key}.json"
            try:
                with file.open("x", encoding="utf-8") as out:
                    json.dump(
                        {"url": url, "note": _text(note), "role": "reference-only"},
                        out,
                        ensure_ascii=False,
                        indent=2,
                    )
                typer.echo(f"Saved {url}")
            except FileExistsError:
                if not file.is_file() or file.is_symlink():
                    raise ValueError("Invalid bookmark path.") from None
                typer.echo(f"Kept {url}")
    except (OSError, RuntimeError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc


@app.command("list")
def list_links(song: str) -> None:
    """Read only your own saved links and notes."""
    try:
        files = sorted(_bookmarks(song).glob("pin-*.json"))
        if not files:
            typer.echo("No saved links.")
        for file in files:
            if file.is_symlink() or not file.is_file():
                raise ValueError("Invalid bookmark path.") from None
            row = json.loads(file.read_text(encoding="utf-8"))
            typer.echo(f"{normalize(row['url'])}  {_text(row['note'])}")
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise typer.BadParameter(
            "Cannot read private bookmarks. Check song ID and files."
        ) from exc


def _page(path: str, token: str) -> dict:
    # Fixed host and no redirect following. Discard provider error bodies.
    conn = HTTPSConnection("api.pinterest.com", timeout=12)
    try:
        conn.request("GET", path, headers={"Authorization": f"Bearer {token}"})
        response = conn.getresponse()
        if response.status != 200:
            detail = {
                401: "Check token expiry.",
                403: "Check app and read scopes.",
                429: "Rate limit reached. Try later.",
            }.get(response.status, "Try later.")
            raise ValueError(f"Pinterest HTTP {response.status}. {detail}")
        return json.loads(response.read(4_000_000))
    finally:
        conn.close()


@app.command()
def live(
    board_id: Annotated[str | None, typer.Option()] = None,
    limit: Annotated[int, typer.Option(min=1, max=100)] = 25,
) -> None:
    """View authorized boards, or Pins on one board. Results are transient."""
    if board_id is not None and not re.fullmatch("[0-9]{1,32}", board_id):
        raise typer.BadParameter("Use a numeric board ID.")
    token = os.environ.get("PINTEREST_ACCESS_TOKEN", "").strip()
    if not token or not token.isascii() or not token.isprintable():
        raise typer.BadParameter(
            "Set PINTEREST_ACCESS_TOKEN privately, or use add/list offline."
        )
    endpoint = f"/v5/boards/{board_id}/pins" if board_id else "/v5/boards"
    query = {"page_size": str(min(25, limit))}
    seen = set()
    try:
        for _ in range(10):
            data = _page(endpoint + "?" + urlencode(query), token)
            if not isinstance(data, dict) or not isinstance(data.get("items"), list):
                raise ValueError("Unexpected Pinterest response.")
            for item in data["items"]:
                if not isinstance(item, dict):
                    continue
                key = str(item.get("id", ""))
                if key in seen or not re.fullmatch("[0-9]{1,32}", key):
                    continue
                seen.add(key)
                label = _text(str(item.get("title" if board_id else "name") or "Untitled"))
                source = f"https://www.pinterest.com/pin/{key}/" if board_id else key
                typer.echo(f"Pinterest  {source}  {label[:160]}")
                if len(seen) >= limit:
                    return
            marker = data.get("bookmark")
            if not marker:
                if not seen:
                    typer.echo("No accessible results.")
                return
            if not isinstance(marker, str) or marker == query.get("bookmark"):
                break
            query["bookmark"] = marker
        typer.echo("Stopped at pagination limit. Results may be incomplete.")
    except (HTTPException, OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise typer.BadParameter(
            "Pinterest unavailable. Try again or use offline links."
        ) from exc
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc
