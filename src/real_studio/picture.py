"""Build on the exact timeline. Wipes spend outgoing handles, never music time."""

from fractions import Fraction
from uuid import uuid4

from .media import run, tool
from .plan import Plan, snapshot
from .selects import framing, geometry
from .workspace import private_path


def handles(plan, videos):
    notes = []
    extra = []
    for i, (s, v) in enumerate(zip(plan.shots, videos, strict=True)):
        p = s.picture
        transition = p.transition if p else "cut"
        frames = 0
        warning = ""
        if transition.startswith("wipe") or transition == "mask":
            frames = plan.frame(s.end + p.handle) - plan.frame(s.end)
            if (
                i + 1 == len(videos)
                or not frames
                or s.source + s.end - s.start + p.handle > v["ms"]
                or frames >= plan.frame(plan.shots[i + 1].end) - plan.frame(s.end)
            ):
                transition = "cut"
                warning = "Insufficient handle or next shot. Used cut"
                frames = 0
        if transition == "match":
            warning = "Check motion direction across cut"
        extra.append(frames)
        notes.append(
            dict(
                transition=transition,
                warning=warning,
                note=p.note if p else "",
                frames=frames,
                transfer=v.get("color_transfer", "unspecified SDR assumed"),
            )
        )
    return extra, notes


def framing_for(shot, crop, stream, size, count):
    transfer = stream.get("color_transfer", "unknown")
    if transfer not in ("unknown", "bt709", "smpte170m", "bt470bg", "iec61966-2-1") or (
        "2020" in stream.get("color_primaries", "")
    ):
        raise ValueError("Convert HDR or unsupported transfer to SDR BT.709 before rendering")
    graph = framing(crop, *size)
    tags = ("color_space", "color_transfer", "color_primaries")
    if all(stream.get(k, "unknown") != "unknown" for k in tags):
        graph += ",colorspace=all=bt709:range=tv"
    p = shot.picture
    if p and (p.end_x is not None or p.end_y is not None):
        if shot.wide:
            raise ValueError("Animated crop requires fill framing")
        end = geometry(
            stream,
            shot.x if p.end_x is None else p.end_x,
            shot.y if p.end_y is None else p.end_y,
        )

        def coord(k):
            return f"'{crop[k]}+({end[k] - crop[k]})*min(1,n/{max(count - 1, 1)})'"

        graph = graph.replace(
            f":{crop['left']}:{crop['top']}:exact", f":{coord('left')}:{coord('top')}:exact"
        )
    if p and p.exposure:
        graph += f",eq=brightness={p.exposure}"
    return graph


def join_tracks(plan, graph, extra):
    current = "v0"
    fps = Fraction(plan.fps)
    for i, s in enumerate(plan.shots[:-1]):
        if extra[i] and s.picture.transition == "mask":
            boundary = plan.frame(s.end)
            graph.extend(
                [
                    f"[{current}]split[pre{i}][tail{i}]",
                    f"[pre{i}]trim=end_frame={boundary}[before{i}]",
                    f"[tail{i}]trim=start_frame={boundary},setpts=PTS-STARTPTS,format=gbrp[a{i}]",
                    f"[v{i + 1}]split[head{i}][rest{i}]",
                    f"[head{i}]trim=end_frame={extra[i]},format=gbrp[b{i}]",
                    f"[rest{i}]trim=start_frame={extra[i]},setpts=PTS-STARTPTS[after{i}]",
                    f"[a{i}][b{i}][matte{i}]maskedmerge,format=yuv420p[mix{i}]",
                    f"[before{i}][mix{i}][after{i}]concat=n=3:v=1:a=0,"
                    f"settb=1/({plan.fps}),setpts=N[j{i}]",
                ]
            )
            current = f"j{i}"
            continue
        if extra[i]:
            duration = extra[i] / float(fps)
            offset = plan.frame(s.end) / float(fps)
            op = f"xfade=transition={s.picture.transition}:duration={duration}:offset={offset}"
        else:
            op = "concat=n=2:v=1:a=0"
        graph.append(f"[{current}][v{i + 1}]{op},settb=1/({plan.fps}),setpts=N[j{i}]")
        current = f"j{i}"
    return f"[{current}]setpts=N/({plan.fps}*TB)"


def loop(revision: str, run_id: str):
    """Join the final and first second of a preview for seam review."""
    plan = Plan.model_validate(snapshot(revision)["plan"])
    video = private_path("productions", "renders", revision, run_id, "preview.mp4")
    dest = private_path("cache", "loops", uuid4().hex + ".mp4")
    dest.parent.mkdir(exist_ok=True, parents=True)
    t = plan.length / 1000
    d = min(1, t / 2)
    graph = []
    for i, start in enumerate((t - d, 0)):
        graph.extend(
            [
                f"[0:v]trim=start={start}:duration={d},setpts=PTS-STARTPTS[v{i}]",
                f"[0:a]atrim=start={start}:duration={d},asetpts=PTS-STARTPTS[a{i}]",
            ]
        )
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-i",
        video,
        "-filter_complex",
        ";".join(graph + ["[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]"]),
        "-map",
        "[v]",
        "-map",
        "[a]",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-c:a",
        "aac",
        dest,
    )
    return dict(loop=dest)
