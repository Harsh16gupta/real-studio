"""Single-owner loopback service. Only server-generated IDs address private files."""

import errno
import hmac
import json
import os
import re
import secrets
import shutil
import socket
import sqlite3
import time
from threading import Lock
from typing import Annotated, Literal
from uuid import uuid4

import typer
from flask import Flask, abort, request
from pydantic import Field
from waitress import create_server
from werkzeug.exceptions import HTTPException

from .catalog import intake
from .jobs import replace
from .media import digest
from .plan import Key, Strict
from .review import attach
from .workspace import private_path

CHUNK = 1024 * 1024
MAX_SIZE = 512 * CHUNK


class Transfer(Strict):
    sha256: Key
    size: int = Field(gt=0, le=MAX_SIZE)
    role: Literal["music", "footage", "reference"]
    attribution: str = Field(default="", max_length=250)
    evidence: str = Field(default="", max_length=500)
    approved: bool = False


class InsufficientStorage(HTTPException):
    code = 507
    description = "Insufficient storage"


def reserve(path, size):
    if shutil.disk_usage(path).free < 2 * size + 128 * CHUNK:
        raise InsufficientStorage()


def create_app(passcode, port=8787):
    if len(passcode) < 24:
        raise ValueError("Use a random access code")
    app = Flask(__name__)
    app.config.update(MAX_CONTENT_LENGTH=CHUNK, TRUSTED_HOSTS=["127.0.0.1", "localhost"])
    sessions = {}
    transfers = Lock()

    @app.before_request
    def authenticate():
        if request.host not in {f"127.0.0.1:{port}", f"localhost:{port}"}:
            abort(403)
        if request.method not in ("GET", "HEAD"):
            if request.headers.get("X-Studio") != "1" or request.headers.get(
                "Origin"
            ) != request.host_url.rstrip("/"):
                abort(403)
        if request.endpoint in ("login", "index", "static"):
            return
        if sessions.get(request.cookies.get("studio"), 0) <= time.monotonic():
            abort(401)

    @app.after_request
    def headers(response):
        response.headers.update(
            {
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "Referrer-Policy": "no-referrer",
                "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; "
                "object-src 'none'; base-uri 'none'",
            }
        )
        return response

    @app.errorhandler(HTTPException)
    def denied(exc):
        return {"error": exc.name}, exc.code

    def invalid(exc):
        return {"error": "Check media, timing, permission and local storage"}, 400

    for kind in [ValueError, OSError, sqlite3.Error, RuntimeError]:
        app.register_error_handler(kind, invalid)

    @app.post("/login")
    def login():
        if not hmac.compare_digest(request.get_data(), passcode.encode()):
            abort(401)
        token = secrets.token_urlsafe(32)
        sessions[token] = time.monotonic() + 8 * 3600
        response = app.json.response({"ok": True})
        response.set_cookie("studio", token, httponly=True, samesite="Strict", max_age=28800)
        return response

    @app.post("/logout")
    def logout():
        sessions.pop(request.cookies.get("studio"), None)
        response = app.json.response({"ok": True})
        response.delete_cookie("studio")
        return response

    @app.post("/uploads")
    def begin():
        spec = Transfer.model_validate_json(request.get_data())
        if spec.approved and (not spec.evidence.strip() or spec.role == "reference"):
            abort(400)
        root = private_path("inbox", "transfers")
        root.mkdir(exist_ok=True, parents=True, mode=0o700)
        with transfers:
            for p in root.iterdir():
                if not re.fullmatch("[0-9a-f]{32}", p.name) or p.is_symlink() or not p.is_dir():
                    continue
                meta = private_path("inbox", "transfers", p.name, "request.json")
                partial = private_path("inbox", "transfers", p.name, "data")
                receipt = private_path("inbox", "transfers", p.name, "receipt.json")
                if meta.exists() and json.loads(meta.read_bytes()) == spec.model_dump():
                    if receipt.exists():
                        return json.loads(receipt.read_bytes())
                    if partial.exists():
                        return dict(id=p.name, offset=partial.stat().st_size)
                if not receipt.exists() and time.time() - p.stat().st_mtime > 86400:
                    shutil.rmtree(p)
            reserve(root, spec.size)
            uid = uuid4().hex
            folder = root / uid
            folder.mkdir(mode=0o700)
            (folder / "data").touch(mode=0o600)
            replace(folder / "request.json", spec.model_dump())
            return dict(id=uid, offset=0), 201

    @app.route("/uploads/<uid>", methods=["GET", "PUT", "POST"])
    def transfer(uid):
        if not re.fullmatch("[0-9a-f]{32}", uid):
            abort(404)

        def file(name):
            return private_path("inbox", "transfers", uid, name)

        with transfers:
            if not file("request.json").is_file():
                abort(404)
            if file("receipt.json").exists():
                return json.loads(file("receipt.json").read_bytes())
            spec = Transfer.model_validate_json(file("request.json").read_bytes())
            path = file("data")
            offset = path.stat().st_size
            if request.method == "GET":
                return dict(id=uid, offset=offset)
            if request.method == "PUT":
                start = request.args.get("offset", type=int)
                chunk = request.get_data()
                if (
                    start is None
                    or not 0 <= start <= offset
                    or not chunk
                    or start + len(chunk) > spec.size
                ):
                    abort(409)
                with path.open("r+b") as out:
                    out.seek(start)
                    if start < offset:
                        if out.read(len(chunk)) != chunk:
                            abort(409)
                    else:
                        reserve(path, len(chunk))
                        out.write(chunk)
                        out.flush()
                        os.fsync(out.fileno())
                        offset += len(chunk)
                        os.utime(path.parent, None)
                return dict(id=uid, offset=offset)
            if offset != spec.size:
                abort(409)
            if digest(path) != spec.sha256:
                path.write_bytes(b"")
                abort(422)
            reserve(path, spec.size)
            item = intake(
                path,
                spec.role,
                "private upload",
                spec.attribution,
                spec.evidence,
                spec.approved,
                copy=True,
            )
            result = dict(id=uid, offset=offset, asset=item["id"], sha256=spec.sha256)
            replace(file("receipt.json"), result)
            path.unlink()
            return result

    attach(app)
    return app


def studio_server(
    port: Annotated[int, typer.Option(min=0, max=65535, help="Use 0 for a free port.")] = 8787,
):
    """Start a private loopback studio. Keep the temporary access code in this terminal."""
    try:
        listener = socket.create_server(("127.0.0.1", port))
    except OSError as exc:
        if exc.errno == errno.EADDRINUSE:
            message = (
                f"Port {port} is already in use. Check for an existing studio or "
                "run real-studio serve --port 0 to choose a free port."
            )
        else:
            message = f"Cannot listen on port {port}. {exc.strerror}"
        typer.echo(message, err=True)
        raise typer.Exit(1) from exc

    # Pass the same bound socket to Waitress so another process cannot claim the port.
    with listener:
        port = listener.getsockname()[1]
        pin = secrets.token_urlsafe(24)
        server = create_server(
            create_app(pin, port),
            sockets=[listener],
            threads=3,
            max_request_body_size=CHUNK + 1,
            expose_tracebacks=False,
        )
        try:
            typer.echo(f"Local studio http://127.0.0.1:{port}   Session code {pin}")
            server.run()
        finally:
            server.close()
