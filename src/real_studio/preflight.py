"""Verify the actual encode, probe and decode path."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Annotated, Literal

import typer

from .media import probe, run, tool
from .workspace import private_path

SAMPLE = """[Script Info]
ScriptType: v4.00+
PlayResX: 360
PlayResY: 640
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,5,10,10,10,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.00,Default,,0,0,0,,Midnight\\Nनमस्ते\\Nਪੰਜਾਬੀ
"""  # noqa: E501


def sample(folder, ff, size):
    (folder / "sample.ass").write_text(SAMPLE)
    run(
        ff,
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"testsrc2=s={size}:r=30:d=1",
        "-f",
        "lavfi",
        "-i",
        "sine=sample_rate=48000:duration=1",
        "-vf",
        "ass=sample.ass",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "test.mp4",
        cwd=folder,
    )
    return folder / "test.mp4"


def inspect_file(path, fp, size):
    streams = probe(path, fp)["streams"]
    v, a = streams
    if (
        v["codec_name"],
        v["nb_frames"],
        f"{v['width']}x{v['height']}",
        v["pix_fmt"],
        a["codec_name"],
        a["sample_rate"],
    ) != ("h264", "30", size, "yuv420p", "aac", "48000"):
        raise ValueError("stream mismatch")


def preflight(
    ffmpeg: Path | None = None,
    ffprobe: Path | None = None,
    font: Annotated[list[str] | None, typer.Option()] = None,
    profile: Literal["preview", "master"] = "master",
    as_json: Annotated[bool, typer.Option("--json")] = False,
):
    """Exercise a 30-frame vertical export in the private workspace."""
    results = []

    def record(name, version="", remedy="", status="pass"):
        results.append(dict(check=name, status=status, version=version, remedy=remedy))

    size = "1080x1920" if profile == "master" else "360x640"
    try:
        stage, remedy = "workspace", "Choose a writable private REAL_STUDIO_HOME outside Git"
        home = private_path()
        with TemporaryDirectory(dir=home) as tmp:
            record(stage)
            bins = []
            for name, path in [("ffmpeg", ffmpeg), ("ffprobe", ffprobe)]:
                stage, remedy = name, f"Provide a working --{name} executable"
                binary = tool(name, path)
                bins.append(binary)
                record(name, run(binary, "-version").decode().split()[2])
            ff, fp = bins
            for family in font or []:
                stage, remedy = "font", "Install the requested font or choose another family"
                found = run(tool("fc-match"), "-f", "%{family}", "--", family).decode()
                if family.casefold() not in found.casefold().split(","):
                    raise ValueError("font unavailable")
                record(stage, found)
            stage, remedy = "encode", "Check libx264, AAC and libass support"
            path = sample(Path(tmp), ff, size)
            record(stage, size)
            stage, remedy = "streams", "Expected 30 H.264 yuv420p frames and 48 kHz AAC"
            inspect_file(path, fp, size)
            record(stage)
            stage, remedy = "decode", "Check H.264 and AAC decoders"
            run(ff, "-v", "error", "-xerror", "-i", path, "-map", "0", "-f", "null", "-")
            record(stage)
            try:
                modes = run(ff, "-hwaccels").decode().splitlines()[1:]
                record("acceleration", ", ".join(filter(None, modes)), status="listed only")
            except ValueError:
                record("acceleration", status="optional")
    except (OSError, ValueError, IndexError, KeyError, RuntimeError, TypeError):
        record(stage, remedy=remedy, status="fail")
    typer.echo(
        json.dumps(results)
        if as_json
        else "\n".join(
            "{check} {status} {version} {remedy}".format(**row).strip() for row in results
        )
    )
    if results[-1]["status"] == "fail":
        raise typer.Exit(1)
