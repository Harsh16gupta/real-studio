"""Offline assembly. Only publish a complete, decoded directory to the private workspace."""

import json
import shutil
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from .catalog import asset, record_usage
from .media import INPUT, digest, probe, run, tool
from .picture import framing_for, handles, join_tracks
from .plan import Plan, resolve, snapshot
from .preflight import SAMPLE
from .workspace import private_path


def stamp(ms):
    cs = (ms + 5) // 10
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def subtitles(plan):
    header = (
        SAMPLE.split("Dialogue:")[0].replace("X: 360", "X: 1080").replace("Y: 640", "Y: 1920")
    )
    style = plan.style
    color = bytes.fromhex(style.color[1:])[::-1].hex()
    for line in plan.lines:
        pos = round(1920 * style.y)
        tags = (
            rf"{{\an5\pos(540,{pos})\fn{line.font or style.font}\fs{style.size}"
            rf"\1c&H{color}&\bord2\blur0.6\q2}}"
        )
        text = line.text.replace("\n", r"\N")
        accent = bytes.fromhex(style.accent[1:])[::-1].hex()
        if style.motion == "highlight":
            text = (
                rf"{{\1c&H{accent}&}}"
                + text.split(" ", 1)[0]
                + rf"{{\1c&H{color}&}}"
                + text[len(text.split(" ", 1)[0]) :]
            )
        if style.motion == "reveal":
            duration = min(820, (line.end - line.start) // 2)
            tags = tags[:-1] + rf"\clip(0,0,0,1920)\t(0,{duration},\clip(0,0,1080,1920))}}"
        header += (
            f"Dialogue: 0,{stamp(line.start)},{stamp(line.end)},Default,,0,0,0,,{tags}{text}\n"
        )
    return header


def picture_inputs(plan, data, folder, final):
    size = (1080, 1920) if final else (540, 960)
    args = [tool("ffmpeg"), "-v", "error", "-xerror", "-filter_complex_threads", "2"]
    graph = []
    streams = [asset(s.asset, verify=False) for s in plan.shots]
    extra, notes = handles(plan, [v["streams"]["video"] for v in streams])
    (folder / "picture.json").write_text(json.dumps(notes, indent=2))
    for i, (s, crop) in enumerate(zip(plan.shots, data["crops"], strict=True)):
        src = streams[i]
        stream = src["streams"]["video"]
        count = plan.frame(s.end) - plan.frame(s.start) + extra[i]
        filters = framing_for(s, crop, stream, size, count - extra[i])
        args.extend([*INPUT, "-threads", "1", "-ss", str(s.source / 1000), "-i", src["path"]])
        graph.append(
            f"[{i}:{stream['index']}]setpts=PTS-STARTPTS,fps={plan.fps},"
            f"{filters},format=yuv420p,tpad=stop_mode=clone:stop_duration=0.1,"
            f"trim=end_frame={count},settb=1/({plan.fps}),setpts=N[v{i}]"
        )
    index = len(plan.shots)
    for i, s in enumerate(plan.shots):
        if extra[i] and s.picture.matte:
            matte = asset(s.picture.matte, "footage", verify=False)
            args.extend([*INPUT, "-threads", "1", "-i", matte["path"]])
            graph.append(
                f"[{index}:{matte['streams']['video']['index']}]"
                f"fps={plan.fps},scale={size[0]}:{size[1]},format=gray,format=gbrp,"
                f"trim=end_frame={extra[i]},settb=1/({plan.fps}),setpts=N[matte{i}]"
            )
            index += 1
    chain = join_tracks(plan, graph, extra)
    if plan.style.grade == "midnight":
        chain += ",colorbalance=rs=-0.025:bs=0.055:rh=0.035:bh=-0.025:pl=1"
    return args, graph, chain + ",format=yuv420p"


def cache_picture(plan, data, folder, final):
    """Lossless graded frames without text or sound, at the target frame rate."""
    args, graph, chain = picture_inputs(plan, data, folder, final)
    graph.append(chain + "[out]")
    path = folder / "picture.mkv"
    run(
        *args,
        "-filter_complex",
        ";".join(graph),
        "-map",
        "[out]",
        "-map_metadata",
        "-1",
        "-c:v",
        "ffv1",
        "-threads",
        "2",
        "-r",
        plan.fps,
        path,
        timeout=3600,
    )
    count = run(
        tool("ffprobe"),
        "-v",
        "error",
        "-count_frames",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=nb_read_frames",
        "-of",
        "csv=p=0",
        path,
        timeout=1800,
    )
    if int(count) != data["frames"]:
        raise ValueError("Incomplete cached picture")
    return path


def encode(plan, data, folder, final, track=None):
    for info in data["fonts"].values():
        (folder / "fonts").mkdir(exist_ok=True)
        shutil.copyfile(info["path"], folder / "fonts" / Path(info["path"]).name)
    (folder / "text.ass").write_text(subtitles(plan))
    if track:
        shutil.copyfile(track.with_suffix(".json"), folder / "picture.json")
        args = [
            tool("ffmpeg"),
            "-v",
            "error",
            "-xerror",
            "-filter_complex_threads",
            "2",
            "-i",
            track,
        ]
        graph = []
        chain = f"[0:v]settb=1/({plan.fps}),setpts=N"
        n = 1
    else:
        args, graph, chain = picture_inputs(plan, data, folder, final)
        n = args.count("-i")
    music = asset(plan.music, verify=False)
    stream = music["streams"]["audio"]
    args.extend([*INPUT, "-i", music["path"]])
    if plan.lines:
        chain += ",ass=text.ass:fontsdir=fonts:shaping=complex"
    graph.append(chain + ",format=yuv420p[out]")
    graph.append(
        f"[{n}:{stream['index']}]atrim=start={plan.offset / 1000}:"
        f"duration={plan.length / 1000},asetpts=PTS-STARTPTS,aresample=48000[a]"
    )
    path = folder / ("music.mp4" if final else "preview.mp4")
    run(
        *args,
        "-filter_complex",
        ";".join(graph),
        "-map",
        "[out]",
        "-map",
        "[a]",
        "-map_metadata",
        "-1",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-crf",
        "17" if final else "21",
        "-preset",
        "medium" if final else "veryfast",
        "-r",
        plan.fps,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        path,
        cwd=folder,
        timeout=3600,
    )
    return path


def verify(path, plan, final, silent=False):
    return verify_profile(path, plan.fps, plan.frame(plan.length), final, silent)


def verify_profile(path, fps, frames, final, silent=False):
    streams = probe(path)["streams"]
    size = (1080, 1920) if final else (540, 960)
    v = streams[0]
    if (
        len(streams) != (1 if silent else 2)
        or v["codec_name"] != "h264"
        or v["pix_fmt"] != "yuv420p"
        or (v["width"], v["height"]) != size
        or Fraction(v["avg_frame_rate"]) != Fraction(fps)
        or int(v["nb_frames"]) != frames
    ):
        raise ValueError("Unexpected video profile or frame count")
    if not silent:
        a = streams[1]
        if (
            a["codec_name"] != "aac"
            or a["sample_rate"] != "48000"
            or a["channels"] != 2
            or abs(float(a["duration"]) - float(v["duration"])) > 1 / float(Fraction(fps))
        ):
            raise ValueError("Audio profile or duration mismatch")
    run(
        tool("ffmpeg"),
        "-v",
        "error",
        "-xerror",
        "-i",
        path,
        "-map",
        "0",
        "-f",
        "null",
        "-",
        timeout=1800,
    )
    packets = (
        run(
            tool("ffmpeg"),
            "-v",
            "error",
            "-i",
            path,
            "-map",
            "0:v",
            "-c",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        )
        .decode()
        .strip()
    )
    return dict(
        sha256=digest(path),
        picture=packets,
        frames=int(v["nb_frames"]),
        duration=v["duration"],
        size=list(size),
        audio=not silent,
    )


def render(revision: str, final: bool = False):
    """Render a preview or --final music and silent pair from a validated revision."""
    return render_resolved(revision, final)


def render_resolved(revision, final, track=None):
    data = snapshot(revision)
    plan = Plan.model_validate(data["plan"])
    if resolve(plan, preview=not final) != data:
        raise ValueError("Sources or fonts changed. Revalidate the plan")
    dest = private_path("productions", "renders", revision, uuid4().hex)
    dest.parent.mkdir(parents=True, exist_ok=True)
    versions = {
        name: run(tool(name), "-version").decode().split()[2] for name in ("ffmpeg", "ffprobe")
    }
    with TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp)
        music = encode(plan, data, folder, final, track)
        files = {music.name: verify(music, plan, final)}
        if final:
            silent = folder / "silent.mp4"
            run(
                tool("ffmpeg"),
                "-v",
                "error",
                "-i",
                music,
                "-map",
                "0:v:0",
                "-c:v",
                "copy",
                "-an",
                "-movflags",
                "+faststart",
                silent,
            )
            files[silent.name] = verify(silent, plan, True, True)
            if files[music.name]["picture"] != files[silent.name]["picture"]:
                raise ValueError("Remux changed video packets")
        qa = dict(revision=revision, offset=plan.offset, tools=versions, files=files)
        (folder / "qa.json").write_text(json.dumps(qa, indent=2))
        folder.rename(dest)
    if final:
        for shot in plan.shots:
            record_usage(
                data["hashes"][shot.asset],
                shot.source,
                shot.source + shot.end - shot.start,
                revision,
            )
    return dict(directory=dest, **qa)
