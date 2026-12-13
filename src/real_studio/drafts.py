"""Sample-locked private portrait drafts. No publishing or approval side effects."""

import hashlib
import math
import random
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from PIL import Image, ImageDraw, ImageFont

from .assessment import assess
from .catalog import asset
from .choreography import choreography
from .contracts import Scene, verify_pair
from .director import direct
from .hooks import audition, choose, song_map
from .inspiration import research
from .media import INPUT, digest, probe, run, tool
from .occlusion import Track, picture_filter
from .plan import Line, fingerprint, font_info, store_json
from .preflight import SAMPLE
from .render import stamp
from .response import plan_response, response_filter
from .selects import framing, geometry
from .workspace import private_path

FONT = "Noto Serif"


def canvas(path, seed):
    rng = random.Random(seed)
    im = Image.new("RGB", (540, 960))
    pen = ImageDraw.Draw(im)
    for y in range(960):
        glow = math.exp(-(((y - 300) / 210) ** 2))
        pen.line(
            (0, y, 540, y),
            fill=(round(10 + 23 * glow), round(15 + 37 * glow), round(38 + 100 * glow)),
        )
    for i in range(15):
        r = 72 + i * i * 0.95
        pen.ellipse(
            (270 - r, 300 - r * 0.92, 270 + r, 300 + r * 0.92),
            outline=(77 - i * 2, 102 - i * 2, 183 - i * 3),
        )
    for _ in range(128):
        x, y = rng.randrange(540), rng.randrange(940)
        pen.point((x, y), fill="#af9071")
    for y in range(-63, 64):
        dx = math.sqrt(63**2 - y * y)
        if y < 12 or y % 5:
            pen.line(
                (270 - dx, 300 + y, 270 + dx, 300 + y), fill=(round(189 - 0.8 * y), 222, 255)
            )
    pen.ellipse((241, 229, 356, 344), fill="#21348a")
    for x, y in [(169, 238), (379, 338), (282, 157)]:
        pen.polygon(
            [
                (x, y - 8),
                (x + 1, y - 1),
                (x + 6, y),
                (x + 1, y + 1),
                (x, y + 8),
                (x - 1, y + 1),
                (x - 6, y),
                (x - 1, y - 1),
            ],
            fill="#ffe0aa",
        )
    im.save(path)


def lettering(folder, brief, ms, turn, words, cues):
    header = SAMPLE.split("Dialogue:")[0].replace("360", "540").replace("640", "960")
    info = font_info(FONT, "".join(c["text"] for c in cues) if cues else "".join(words))
    subtitle_y = 480 if brief.type_intent == "band" else 745
    if cues:
        # ASS uses centiseconds. Floor so the selected frame sees its own event.
        events = [
            (
                c["first"] * 100 // 30 * 10,
                c["last"] * 100 // 30 * 10,
                subtitle_y if brief.shot else 540,
                41 if brief.shot else 108,
                c["text"],
                "A6D9FF" if c["word"] and not brief.shot else "FFF9EA",
                not brief.shot and brief.type_intent == "rise",
            )
            for c in cues
        ]
    elif brief.type_intent == "band":
        events = [
            (0, turn, 480, 45, " ".join(words[:2]), "FFF4DB", False),
            (turn, ms, 480, 60, words[2], "A6D9FF", False),
        ]
    elif brief.shot:
        events = [(0, turn, subtitle_y, 41, " ".join(words), "FFF4DB", False)]
    else:
        events = [
            (0, ms, 451, 136, words[0], "FFF9EA", False),
            (turn // 2, ms, 553, 50, words[1], "F4D6AC", False),
            (turn, ms, 643, 122, words[2], "A6D9FF", brief.type_intent == "rise"),
        ]
    for a, b, y, size, text, color, rise in events:
        Line(start=a, end=b, text=text)
        if "\n" in text or not text.strip():
            raise ValueError("Use a single visible line")
        while size >= 24 and ImageFont.truetype(info["path"], size).getlength(text) > 430:
            size -= 2
        if size < 24:
            raise ValueError("Text exceeds portrait safe area")
        pos = rf"\move(270,{y + 42},270,{y},0,460)" if rise else rf"\pos(270,{y})"
        ink = bytes.fromhex(color)[::-1].hex()
        fade = "" if cues else r"\fad(95,230)"
        border = r"\bord1.3\3c&H130C09&\blur1.1" if brief.shot else r"\bord0"
        tags = rf"{{\an5{pos}\fn{FONT}\fs{size}{border}\shad0\q2\1c&H{ink}&{fade}}}"
        header += f"Dialogue: 0,{stamp(a)},{stamp(b)},Default,,0,0,0,,{tags}{text}\n"
    (folder / "text.ass").write_text(header)
    return info["sha256"]


def render_draft(
    folder, song, hook, brief, shot, audio, words, *, parent=None, depth=0, final=False
):
    folder.mkdir()
    duration = (hook.end - hook.start) / song.rate
    frames = round(duration * 30)
    ms = round(duration * 1000)
    attacks = [
        round((t - hook.start) * 1000 / song.rate)
        for t in song.beats
        if hook.start < t < hook.end and 0.3 < (t - hook.start) / (hook.end - hook.start) < 0.7
    ]
    turn = min(attacks, key=lambda t: abs(t - ms / 2), default=ms // 2)
    cues = choreography(song, hook)
    font = lettering(folder, brief, ms, turn, words, cues)
    seed = int(hook.revision[:8], 16)
    if shot:
        src = asset(shot["id"], "footage")
        if src["hash"] != shot["digest"] or shot["end"] - shot["start"] < math.ceil(
            duration * 1000
        ):
            raise ValueError("Stale or short shot")
        v = src["streams"]["video"]
        args = [*INPUT, "-ss", str(shot["start"] / 1000), "-i", src["path"]]
        graph = (
            framing(geometry(v, shot["anchor"]), *((1080, 1920) if final else (540, 960)))
            + ",eq=contrast=1.04:saturation=0.93"
        )
        stream = v["index"]
    else:
        canvas(folder / "paper.png", seed)
        args = ["-loop", "1", "-framerate", "30", "-i", "paper.png"]
        graph = "scale=1080:1920:flags=lanczos,format=yuv420p" if final else "format=yuv420p"
        stream = 0
    scene = Scene(
        profile="master" if final else "preview",
        design=fingerprint(
            [
                font,
                digest(folder / "text.ass"),
                seed,
                graph,
                shot,
                None if shot else digest(folder / "paper.png"),
            ]
        ),
        version=2,
        hook=hook.revision,
        brief=brief.revision,
        source=shot["id"] if shot else None,
    )
    brief.save()
    scene.save()
    if shot and shot.get("response"):
        picture = response_filter(shot, stream, graph, frames, turn, final)
        occlusion = None
    else:
        picture, occlusion = picture_filter(shot, stream, graph, frames, final)
    output = folder / ("music.mp4" if final else "preview.mp4")
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-xerror",
        *args,
        "-i",
        audio,
        *picture,
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-crf",
        "17",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        "-map_metadata",
        "-1",
        output,
        cwd=folder,
    )
    streams = probe(output)["streams"]
    if len(streams) != 2 or int(streams[0]["nb_frames"]) != frames:
        raise ValueError("Incomplete draft")
    run(tool("ffmpeg"), "-v", "error", "-xerror", "-i", output, "-f", "null", "-")
    sound = run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-i",
        output,
        "-map",
        "0:a",
        "-c",
        "copy",
        "-f",
        "adts",
        "-",
    )
    evidence = dict(
        scene=scene.revision,
        brief=brief.revision,
        hook=hook.revision,
        source=shot,
        occlusion=occlusion,
        frames=frames,
        turn_ms=turn,
        seed=seed,
        font=font,
        lettering=digest(folder / "text.ass"),
        copy="cues" if cues else "authored",
        cues=cues,
        words=words,
        parent=parent,
        depth=depth,
        audio=digest(audio),
        aac=hashlib.sha256(sound).hexdigest(),
        video=digest(output),
        renderer=run(tool("ffmpeg"), "-version").decode().split()[2],
        review="pending",
    )
    store_json(folder / "manifest.json", evidence)
    return scene, evidence


def produce(
    identifier: str,
    start: int | None = None,
    end: int | None = None,
    project: str = "default",
    query: str = "drifting horizon",
    inspiration: str | None = None,
    copy: str = "Stay|a little|longer.",
    layout: str = "auto",
    improve: bool = True,
    response: str = "night",
    track: Path | None = None,
    cue_revision: str | None = None,
    quote: str | None = None,
    occurrence: int | None = None,
):
    """Generate a type-led preview and, when eligible, a matching cinematic take."""
    words = copy.split("|")
    if len(words) != 3:
        raise ValueError("Supply three lines separated by |")
    song = song_map(identifier, cue_revision)
    hook = choose(song, start, end, quote, occurrence)
    song.save()
    hook.save()
    duration = (hook.end - hook.start) / song.rate
    if not 1 <= duration <= 60:
        raise ValueError("Preview supports 1–60 seconds")
    briefs = direct(hook, project, query, inspiration)
    shots = research(query, math.ceil(duration * 1000))
    if not track:
        if layout == "auto" and query != "drifting horizon":
            layout = "hold"
        briefs = plan_response(shots, briefs, math.ceil(duration * 1000), layout, response)
    if track:
        if layout not in ("auto", "hold"):
            raise ValueError("Tracking requires one continuous take")
        mask = Track.model_validate_json(track.read_bytes())
        matches = [
            r
            for r in shots["candidates"]
            if r["id"] == mask.source and r["start"] == mask.start
        ]
        if not matches:
            raise ValueError("Stale tracking source")
        mask.resolve(matches[0], round(duration * 30))
        shots["candidates"] = [dict(matches[0], track=mask.model_dump())]
    root = private_path("productions", "v2", "drafts")
    root.mkdir(parents=True, exist_ok=True)
    dest = root / uuid4().hex
    with TemporaryDirectory(dir=root) as tmp:
        work = Path(tmp) / "collection"
        work.mkdir()
        audio = audition(song, hook)
        pair = []
        records = []
        reviews = {}
        for brief, shot in zip(briefs, [None, *shots["candidates"][:1]], strict=False):
            scene, record = render_draft(
                work / brief.variation, song, hook, brief, shot, audio, words
            )
            folder = work / brief.variation
            initial = assess(folder / "preview.mp4", record, song, hook, brief)
            review = dict(initial=initial, selected=initial["review"], attempts=0)
            reviews[brief.variation] = review
            if (
                improve
                and layout == "auto"
                and shot
                and shot.get("layout") == "cut"
                and initial["technical"]
                and initial["seam"] > 0.12
            ):
                alternative = brief.model_copy(
                    update=dict(
                        premise="Both places coexist as the phrase returns.",
                        turn="Answer across the center band",
                        type_intent="band",
                    )
                )
                candidate = work / "alternative"
                try:
                    child, new = render_draft(
                        candidate,
                        song,
                        hook,
                        alternative,
                        dict(shot, layout="split"),
                        audio,
                        words,
                    )
                    measured = assess(candidate / "preview.mp4", new, song, hook, alternative)
                except (ValueError, OSError):
                    review.update(attempts=1, stop="Could not verify alternative")
                else:
                    review.update(
                        attempts=1,
                        alternative=measured,
                        parent=record["scene"],
                        stop="No measurable improvement",
                    )
                    if (
                        measured["technical"]
                        and measured["seam"] < initial["seam"]
                        and len(measured["findings"]) < len(initial["findings"])
                        and new["aac"] == record["aac"]
                    ):
                        folder.rename(work / "original")
                        candidate.rename(folder)
                        brief, scene, record = alternative, child, new
                        review.update(selected=measured["review"], stop="Reduced loop jump")
            pair.append((brief, scene))
            records.append(record)
        if len(pair) == 2:
            verify_pair(song, hook, pair)
            if records[0]["aac"] != records[1]["aac"]:
                raise ValueError("Audio mismatch")
        store_json(
            work / "collection.json",
            dict(
                hook=hook.model_dump(),
                records=records,
                reviews=reviews,
                rejected=shots["rejected"],
                planning="local deterministic",
                rights="pending",
            ),
        )
        work.rename(dest)
    return dict(
        folder=dest,
        hook=hook.revision,
        drafts=[dest / b.variation / "preview.mp4" for b, _ in pair],
    )
