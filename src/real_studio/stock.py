"""One targeted page per request, never automatically acquire or clear stock."""

import json
import os
import time
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal
from urllib.parse import urlencode, urlsplit

from .catalog import intake
from .plan import fingerprint
from .workspace import private_path

Provider = Literal["pexels", "pixabay"]


def request(provider, query, token):
    if provider == "pexels":
        host, path, params, headers = (
            "api.pexels.com",
            "/v1/videos/search",
            {"query": query},
            {"Authorization": token},
        )
    else:
        host, path, params, headers = (
            "pixabay.com",
            "/api/videos/",
            {"key": token, "q": query},
            {},
        )
    conn = HTTPSConnection(host, timeout=12)
    try:
        conn.request("GET", path + "?" + urlencode(dict(params, per_page=15)), headers=headers)
        response = conn.getresponse()
        if response.status != 200:
            return response.status, None
        return 200, json.loads(response.read(2000000))
    finally:
        conn.close()


def pexels(data):
    for r in data["videos"][:15]:
        yield (
            r["id"],
            r["url"],
            r["user"]["name"],
            r["width"],
            r["height"],
            r["duration"],
            "https://www.pexels.com/license/",
        )


def pixabay(data):
    for r in data["hits"][:15]:
        v = r["videos"]["large"]
        yield (
            r["id"],
            r["pageURL"],
            r["user"],
            v["width"],
            v["height"],
            r["duration"],
            "https://pixabay.com/service/license-summary/",
        )


def shortlist(provider, query):
    token = os.getenv(provider.upper() + "_API_KEY", "").strip()
    if not token:
        raise ValueError("No provider key. Use intake with a local file")
    path = private_path("cache", "stock", fingerprint([provider, query]) + ".json")
    if path.is_file() and 0 <= time.time() - path.stat().st_mtime < 86400:
        return json.loads(path.read_bytes())
    try:
        status, data = request(provider, query, token)
        if status != 200:
            raise ValueError
        rows = []
        for ident, url, author, w, h, d, terms in (pexels if provider == "pexels" else pixabay)(
            data
        ):
            u = urlsplit(url)
            if (
                u.scheme != "https"
                or u.netloc not in (provider + ".com", "www." + provider + ".com")
                or not str(ident).isdigit()
                or not isinstance(author, str)
                or not all(type(n) is int and n > 0 for n in (w, h, d))
            ):
                raise ValueError
            rows.append(
                dict(
                    provider=provider,
                    id=str(ident),
                    url=u._replace(query="", fragment="").geturl(),
                    attribution=author,
                    width=w,
                    height=h,
                    seconds=d,
                    terms=terms,
                    approved=False,
                )
            )
        body = json.dumps(rows)
        if token in body:
            raise ValueError
    except (
        OSError,
        HTTPException,
        ValueError,
        TypeError,
        AttributeError,
        KeyError,
        IndexError,
    ):
        raise ValueError(
            "Stock request failed. Check key, quota and response. Use local intake"
        ) from None
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        dir=path.parent, mode="w", delete=False, delete_on_close=False
    ) as tmp:
        tmp.write(body)
    Path(tmp.name).replace(path)
    return rows


def stock(
    provider: Provider,
    action: str,
    brief: str,
    orientation: Literal["portrait", "landscape", "any"] = "any",
    seconds: int = 1,
    pick: str | None = None,
    file: Path | None = None,
):
    """Find up to five candidates. Pair --pick ID with a manually obtained --file."""
    if not action.strip() or not brief.strip() or len(action) > 100 or seconds < 1:
        raise ValueError("Use a specific action, brief and positive duration")
    rows = [
        dict(row, brief=brief)
        for row in shortlist(provider, action)
        if row["seconds"] >= seconds
        and (
            orientation == "any"
            or (row["height"] > row["width"]) == (orientation == "portrait")
        )
    ][:5]
    if file is None and pick is None:
        return rows
    for row in rows:
        if pick == row["id"] and file:
            return intake(
                file,
                "footage",
                f"{row['url']} ({provider} {pick}) {row['terms']}",
                row["attribution"] + " / " + provider,
            )
    raise ValueError("Specify a shortlisted ID and local file")
