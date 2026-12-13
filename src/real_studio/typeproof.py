"""Proof two native-rate transparent layers against the same original picture."""

import shutil
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from PIL import ImageFont

from .media import run, tool
from .plan import Plan, resolve, snapshot
from .render import encode, subtitles
from .workspace import private_path


def placement(plan, data):
    warnings = []
    for i, line in enumerate(plan.lines):
        name = line.font or plan.style.font
        font = ImageFont.truetype(data["fonts"][name]["path"], plan.style.size)
        parts = line.text.splitlines()
        y = plan.style.y * 1920
        height = len(parts) * plan.style.size * 0.68
        if (
            not parts
            or max(font.getlength(p) for p in parts) > 940
            or y - height < 150
            or y + height > 1580
        ):
            warnings.append(i)
    return warnings


def typeproof(revision: str, at: int):
    """Compare a static opening-word accent and a left-to-right mask at edit time AT."""
    data = snapshot(revision)
    plan = Plan.model_validate(data["plan"])
    if resolve(plan) != data or not any(c.start <= at < c.end for c in plan.lines):
        raise ValueError("Use unchanged inputs and choose a time inside a line")
    if "style" in plan.locks:
        raise ValueError("Style is locked")
    warnings = placement(plan, data)
    dest = private_path("productions", "proofs", revision, uuid4().hex)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp)
        clean = plan.model_copy(update={"lines": []})
        video = encode(clean, data, folder, False)
        ff = tool("ffmpeg")
        for treatment in ("highlight", "reveal"):
            plan.style.motion = treatment
            (folder / "text.ass").write_text(subtitles(plan))
            layer = folder / (treatment + ".mkv")
            run(
                ff,
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"color=black@0:s=540x960:r={plan.fps},format=rgba",
                "-vf",
                "ass=text.ass:fontsdir=fonts:alpha=1:shaping=complex,format=bgra",
                "-frames:v",
                str(data["frames"]),
                "-c:v",
                "ffv1",
                "-threads",
                "2",
                layer,
                cwd=folder,
                timeout=1200,
            )
            graph = (
                f"[0:v][1:v]overlay=alpha=premultiplied:format=rgb,"
                f"select=eq(n\\,{int(at * Fraction(plan.fps) / 1000)})"
            )
            run(
                ff,
                "-v",
                "error",
                "-i",
                video,
                "-i",
                layer,
                "-filter_complex",
                graph,
                "-frames:v",
                "1",
                folder / (treatment + ".png"),
            )
        shutil.rmtree(folder / "fonts")
        (folder / "text.ass").unlink()
        folder.rename(dest)
    return dict(directory=dest, unsafe_lines=warnings, at=at)
