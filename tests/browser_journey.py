"""Optional local smoke test using an isolated workspace, real Waitress and Chrome."""

import os
import secrets
import shutil
import socket
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from waitress import create_server

from real_studio.media import run, tool
from real_studio.server import create_app


def ready(page):
    page.locator("video").evaluate("""e => e.readyState>=2 ? true : new Promise(resolve=>
      e.addEventListener('loadeddata',()=>resolve(true),{once:true}))""")


def journey(page, url, code, clip):
    page.set_default_timeout(30000)
    page.goto(url)
    page.fill("#pin", code)
    page.keyboard.press("Enter")
    page.wait_for_selector("main")
    page.click("#uploadBox summary")
    for role in ("music", "footage"):
        page.set_input_files("#file", clip)
        page.select_option("#role", role)
        page.fill("#credit", "Sample " + role)
        page.fill("#evidence", "synthetic")
        page.check("#approved")
        page.click("#upload button")
        expect(page.locator("#status")).to_contain_text("Verified", timeout=30000)
    page.click("#uploadBox summary")
    page.select_option("#mode", "exact")
    page.fill("#duration", "1.6")
    page.click("#audition button")
    page.wait_for_selector("audio")
    page.fill("#lines", "100 | 1500 | Passing light")
    for size in ("82", "98"):
        page.fill("#size", size)
        page.click("#edit button.primary")
        expect(page.locator("#status")).to_contain_text("Draft saved", timeout=30000)
        ready(page)
    page.reload()
    page.wait_for_selector("video")
    ready(page)
    assert page.input_value("#size") == "98"
    assert page.locator("video").evaluate("e=>[e.videoWidth,e.videoHeight]") == [540, 960]
    page.locator("video").evaluate("e=>e.currentTime=1")
    page.click("#compare")
    ready(page)
    assert page.input_value("#size") == "82"
    assert abs(page.locator("video").evaluate("e=>e.currentTime") - 1) < 0.034
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    src = page.locator("video").evaluate("e=>e.src")
    page.click("#logout")
    page.wait_for_selector("#login")
    assert page.request.get(src).status == 401


def smoke():
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Install local Chrome or Chromium with H.264 playback first")
    with TemporaryDirectory() as tmp, sync_playwright() as pw, socket.socket() as sock:
        os.environ["REAL_STUDIO_HOME"] = tmp
        path = Path(tmp) / "sample.mp4"
        run(
            tool("ffmpeg"),
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc2=s=180x320:r=30:d=2",
            "-f",
            "lavfi",
            "-i",
            "sine=duration=2",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            path,
        )
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        code = secrets.token_urlsafe(24)
        server = create_server(create_app(code, port), sockets=[sock], threads=3)
        Thread(target=server.run, daemon=True).start()
        try:
            browser = pw.chromium.launch(executable_path=chrome, headless=True)
            for width in (1360, 390):
                page = browser.new_page(viewport=dict(width=width, height=900))
                journey(page, f"http://127.0.0.1:{port}", code, path)
                page.close()
                print(f"Passed at {width}px")
            browser.close()
        finally:
            server.close()


if __name__ == "__main__":
    smoke()
