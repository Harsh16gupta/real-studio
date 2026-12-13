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


def upload(page, role, path, message):
    with page.expect_file_chooser() as chooser:
        page.click(f'[data-role="{role}"]')
    chooser.value.set_files(path)
    expect(page.locator("#status")).to_contain_text(message, timeout=30000)


def journey(page, url, code, clip):
    page.set_default_timeout(30000)
    page.goto(url)
    page.fill("#pin", code)
    page.keyboard.press("Enter")
    page.wait_for_selector("main")
    assert page.locator("#credit,#evidence,#approved").count() == 0
    expect(page.locator("#guide")).to_contain_text("Add a song")
    upload(page, "music", clip.with_suffix(".wav"), "Song selected")
    expect(page.locator("#music option:checked")).to_contain_text("sample")
    expect(page.locator("#guide")).to_contain_text("Add a video")
    page.click("#generate button")
    page.wait_for_selector("#takes")
    ready(page)
    expect(page.locator("#take option")).to_have_count(1)
    expect(page.locator("#edit .primary")).to_be_disabled()
    page.click("#audition button")
    page.wait_for_selector("audio")
    page.locator("audio").evaluate("""e => e.currentTime>0 ? true : new Promise(resolve=>
        e.addEventListener('timeupdate',()=>resolve(true),{once:true}))""")
    assert page.locator("audio").evaluate("e=>e.currentTime") > 0
    page.select_option("#mode", "trim")
    page.fill("#end", "3100")
    expect(page.locator("#timing")).to_contain_text("inside the song")
    page.fill("#end", "3000")
    assert page.input_value("#hookMode") == "trim"
    page.click("#generate button")
    expect(page.locator("#take option")).to_have_count(2)
    expect(page.locator("#takeNote")).to_contain_text("Type only")
    assert page.request.get(page.locator("#getTake").evaluate("e=>e.href")).status == 200
    page.fill("#lines", "100 | 1500 | Passing light")
    song = page.input_value("#music")
    upload(page, "footage", clip, "Video selected")
    assert page.input_value("#music") == song
    assert page.input_value("#lines") == "100 | 1500 | Passing light"
    expect(page.locator("#footage option:checked")).to_contain_text("sample")
    expect(page.locator("#timing")).to_contain_text("longer video")
    expect(page.locator("#edit .primary")).to_be_disabled()
    page.click("details:has(#reference) summary")
    upload(page, "reference", clip, "Reference saved separately")
    assert page.locator("#footage option").count() == 1
    page.select_option("#mode", "exact")
    page.fill("#duration", "1.6")
    page.click("#audition button")
    page.wait_for_selector("audio")
    expect(page.locator("#edit .primary")).to_be_enabled()
    page.get_by_text("Text style", exact=False).click()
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
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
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
        run(
            tool("ffmpeg"),
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "sine=duration=3",
            "-af",
            "volume=0:enable=between(t\\,1.3\\,1.7)",
            path.with_suffix(".wav"),
        )
        browser = pw.chromium.launch(executable_path=chrome, headless=True)
        for width in (1360, 390):
            os.environ["REAL_STUDIO_HOME"] = str(Path(tmp) / str(width))
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
                code = secrets.token_urlsafe(24)
                server = create_server(create_app(code, port), sockets=[sock], threads=3)
                Thread(target=server.run, daemon=True).start()
                try:
                    page = browser.new_page(viewport=dict(width=width, height=900))
                    journey(page, f"http://127.0.0.1:{port}", code, path)
                    page.close()
                    print(f"Passed at {width}px")
                finally:
                    server.close()
        browser.close()


if __name__ == "__main__":
    smoke()
