"""Share display-space crop math between audition and render."""

from fractions import Fraction
from io import BytesIO
from math import ceil
from uuid import uuid4

from PIL import Image, ImageStat

from .catalog import asset, database
from .media import INPUT, run, tool
from .workspace import private_path


def geometry(video, x=0.5, y=0.5, wide=False, width=1080, height=1920):
    if not 0 <= x <= 1 or not 0 <= y <= 1 or not (2 <= width <= 8192 and 2 <= height <= 8192):
        raise ValueError("Invalid anchor or target")
    if video.get("sample_aspect_ratio", "1:1") not in ("1:1", "0:1", "N/A"):
        raise ValueError("Normalize to square pixels first")
    w, h = video["width"], video["height"]
    if video["rotation"] % 90:
        raise ValueError("Normalize display rotation first")
    if video["rotation"] % 180:
        w, h = h, w
    cw, ch = w, h
    if not wide:
        cw = min(w, round(h * width / height))
        ch = min(h, round(w * height / width))
    left = max(0, min(w - cw, round(w * x - cw / 2)))
    top = max(0, min(h - ch, round(h * y - ch / 2)))
    scale = (min if wide else max)(width / cw, height / ch)
    return dict(left=left, top=top, width=cw, height=ch, scale=round(scale, 4), wide=wide)


def framing(crop, w, h):
    if crop["wide"]:
        return (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
        )
    return (
        "crop={width}:{height}:{left}:{top}:exact=1".format(**crop) + f",scale={w}:{h},setsar=1"
    )


def history(key, start, end):
    with database() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS usage(
            hash TEXT, start INTEGER, end INTEGER, revision TEXT,
            PRIMARY KEY(hash,start,end,revision))""")
        return [
            row[0]
            for row in db.execute(
                """SELECT DISTINCT revision FROM usage
            WHERE hash=? AND start<? AND end>? ORDER BY revision""",
                (key, end, start),
            )
        ]


def frame(source, ms, graph):
    data = run(
        tool("ffmpeg"),
        "-v",
        "error",
        *INPUT,
        "-ss",
        str(ms / 1000),
        "-i",
        source["path"],
        "-map",
        f"0:{source['streams']['video']['index']}",
        "-vf",
        graph,
        "-frames:v",
        "1",
        "-c:v",
        "png",
        "-f",
        "image2pipe",
        "-",
    )
    if not data:
        raise ValueError("No frame at requested time")
    return Image.open(BytesIO(data)).convert("RGB")


def bars(img):
    w, h = img.size
    return any(
        max(ImageStat.Stat(img.crop(box)).mean) < 10
        for box in ((0, 0, w, 4), (0, h - 4, w, h), (0, 0, 4, h), (w - 4, 0, w, h))
    )


def select(
    identifier: str,
    start: int,
    end: int,
    x: float = 0.5,
    y: float = 0.5,
    wide: bool = False,
    width: int = 1080,
    height: int = 1920,
):
    """Sample start, midpoint and final frame. Times are milliseconds."""
    source = asset(identifier)
    video = source["streams"].get("video")
    if not video or not 0 <= start < end <= video["ms"]:
        raise ValueError("Choose a video and a valid half-open range")
    crop = geometry(video, x, y, wide, width, height)
    warnings = []
    if crop["scale"] > 1:
        warnings.append("enlargement")
    rate = video["avg_frame_rate"]
    period = ceil(1000 / Fraction(rate)) if rate != "0/0" else 40
    w, h = round(width * 320 / max(width, height)), round(height * 320 / max(width, height))
    if min(w, h) < 8:
        raise ValueError("Unsupported target aspect")
    sheet = Image.new("RGB", (w * 3, h))
    last = max(start, end - period)
    times = [start, min(last, (start + end) // 2), last]
    for i, ms in enumerate(times):
        img = frame(source, ms, framing(crop, w, h))
        if not wide and bars(img) and "check black borders" not in warnings:
            warnings.append("check black borders")
        sheet.paste(img, (i * w, 0))
    path = private_path("cache", "selects", source["role"], uuid4().hex + ".png")
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    return dict(
        sheet=path,
        times=times,
        crop=crop,
        warnings=warnings,
        role=source["role"],
        approved=bool(source["approved"]),
        reuse=history(source["hash"], start, end),
    )
