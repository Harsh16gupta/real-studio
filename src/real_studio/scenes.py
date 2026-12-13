"""Small display-oriented proxies for an editable scene index."""

from PIL import Image, ImageChops, ImageStat

from .catalog import asset, database
from .media import INPUT, run, tool
from .plan import fingerprint
from .selects import frame, framing, geometry, history
from .workspace import private_path

SCHEMA = """CREATE TABLE IF NOT EXISTS scene(
 id TEXT, start INTEGER, end INTEGER, tags TEXT, anchor REAL,
 motion REAL, color TEXT, signature BLOB, preview TEXT, manual INTEGER,
 PRIMARY KEY(id,start), FOREIGN KEY(id) REFERENCES asset(id))"""


DETAILS = """CREATE TABLE IF NOT EXISTS reference_detail(
 id TEXT,start INTEGER,features TEXT,PRIMARY KEY(id,start),
 FOREIGN KEY(id) REFERENCES asset(id))"""


def describe(frames, flashes, start, end):
    flags = []
    if any(start <= ms < end for ms in flashes):
        flags.append("flash")
    subset = frames[start // 100 : (end + 99) // 100]
    if subset:
        samples = subset[:: max(1, len(subset) // 9)]

        def boxed(img):
            luma = img.convert("L")
            return (
                max(
                    luma.crop((0, 0, 48, 2)).getextrema()[1],
                    luma.crop((0, 25, 48, 27)).getextrema()[1],
                )
                < 22
                and ImageStat.Stat(luma.crop((0, 7, 48, 20))).mean[0] > 36
            )

        if sum(map(boxed, samples)) > len(samples) / 2:
            flags.append("letterbox")
        if start == 0 and change(frames[-1], frames[0]) < 0.05:
            flags.append("similar-endpoints")
    return " ".join(flags)


def change(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 765


def scan(
    identifier: str,
    tags: str = "",
    threshold: float = 0.32,
    cuts: str | None = None,
    x: float = 0.5,
):
    """Detect cuts on a 10 fps proxy. Override all internal cuts with comma-separated ms."""
    src = asset(identifier)
    v = src["streams"].get("video")
    if not v or not 0 < threshold <= 1 or v["ms"] > 600000:
        raise ValueError("Use a video up to ten minutes and a threshold in (0,1]")
    geometry(v, x)
    with database() as db:
        db.execute(SCHEMA)
        prior = {
            r["start"]: dict(r)
            for r in db.execute("SELECT * FROM scene WHERE id=?", (identifier,))
        }
    manual = cuts is not None or any(r["manual"] for r in prior.values())
    raw = run(
        tool("ffmpeg"),
        "-v",
        "error",
        *INPUT,
        "-i",
        src["path"],
        "-map",
        f"0:{v['index']}",
        "-vf",
        "fps=10,scale=48:27",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
        timeout=600,
    )
    step = 48 * 27 * 3
    frames = [
        Image.frombytes("RGB", (48, 27), raw[i : i + step]) for i in range(0, len(raw), step)
    ]
    differences = [change(a, b) for a, b in zip(frames, frames[1:], strict=False)]
    if cuts is not None:
        points = [int(c) for c in cuts.split(",") if c.strip()]
    elif manual:
        points = sorted(set(prior) - {0})
    else:
        points = [
            100 * i
            for i, d in enumerate(differences, 1)
            if d >= threshold and i * 100 < v["ms"]
        ]
    flashes = set()
    if src["role"] == "reference" and not manual:
        cuts_set = set(points)
        for ms in points:
            i = ms // 100
            if (
                ms in cuts_set
                and ms + 100 in cuts_set
                and change(frames[i - 1], frames[i + 1]) < threshold / 4
            ):
                flashes.add(ms)
                cuts_set.difference_update([ms, ms + 100])
        points = sorted(cuts_set)
    edges = [0, *points, v["ms"]]
    if edges != sorted(set(edges)) or len(edges) > 302:
        raise ValueError("Use at most 300 ordered internal cuts")
    rows = []
    for start, end in zip(edges, edges[1:], strict=False):
        prev = prior.get(start, {})
        anchor = x if tags else prev.get("anchor", x)
        crop = geometry(v, anchor)
        img = frame(src, (start + end) // 2, framing(crop, 180, 320))
        sig = img.resize((6, 8)).tobytes()
        color = "#" + img.resize((1, 1)).tobytes().hex()
        motion = differences[start // 100 : max(start // 100, (end - 1) // 100)]
        path = private_path(
            "cache", "scenes", fingerprint([identifier, start, end, anchor]) + ".png"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path)
        rows.append(
            (
                identifier,
                start,
                end,
                tags or prev.get("tags", ""),
                anchor,
                round(sum(motion) / max(1, len(motion)), 4),
                color,
                sig,
                str(path),
                int(manual),
            )
        )
    with database() as db:
        db.execute("DELETE FROM scene WHERE id=?", (identifier,))
        db.executemany("INSERT INTO scene VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
        if src["role"] == "reference":
            db.execute(DETAILS)
            db.execute("DELETE FROM reference_detail WHERE id=?", (identifier,))
            db.executemany(
                "INSERT INTO reference_detail VALUES(?,?,?)",
                [(identifier, r[1], describe(frames, flashes, r[1], r[2])) for r in rows],
            )
    return dict(id=identifier, boundaries=edges, manual=manual)


def search(query: str, unused: bool = False, references: bool = False, limit: int = 12):
    """Search approved footage or a separate reference collection by exact tag words."""
    words = set(query.casefold().split())
    with database() as db:
        db.execute(SCHEMA)
        rows = list(
            db.execute(
                """SELECT scene.*,hash FROM scene JOIN asset USING(id)
            WHERE role=? AND (approved=1 OR role='reference') ORDER BY id,start""",
                ("reference" if references else "footage",),
            )
        )
    result = []
    groups = []
    for row in rows:
        tags = set(row["tags"].casefold().split())
        if not words <= tags:
            continue
        used = history(row["hash"], row["start"], row["end"])
        if unused and used:
            continue
        sig = row["signature"]
        group = next(
            (
                i
                for i, s in enumerate(groups)
                if sum(abs(a - b) for a, b in zip(s, sig, strict=True)) / len(sig) < 7
            ),
            len(groups),
        )
        if group == len(groups):
            groups.append(sig)
        item = {
            k: row[k]
            for k in ("id", "start", "end", "tags", "anchor", "color", "motion", "preview")
        }
        result.append(
            dict(
                item,
                reuse=used,
                group=group,
                reason=sorted(words),
                role="reference" if references else "footage",
            )
        )
    result.sort(key=lambda s: (bool(s["reuse"]), s["motion"], s["id"], s["start"]))
    return result[: max(1, min(limit, 100))]
