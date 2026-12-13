"""Composite approved, externally tracked portrait mattes on the picture clock."""

from fractions import Fraction
from typing import Literal

from .catalog import asset
from .media import INPUT
from .plan import Anchor, Key, Strict, Time


class Track(Strict):
    version: Literal[1]
    source: str
    digest: Key
    start: Time
    anchor: Anchor
    matte: str
    matte_digest: Key
    confidence: Anchor

    def resolve(self, shot, frames):
        if (self.source, self.digest, self.start, self.anchor) != (
            shot["id"],
            shot["digest"],
            shot["start"],
            shot["anchor"],
        ):
            raise ValueError("Stale tracking source or transform")
        mask = asset(self.matte, "footage")
        v = mask["streams"]["video"]
        if (
            mask["hash"] != self.matte_digest
            or self.matte_digest == self.digest
            or v["rotation"]
            or v["width"] * 16 != v["height"] * 9
            or v.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A", "0:1")
            or Fraction(v["avg_frame_rate"]) != 30
            or round(v["ms"] * 30 / 1000) != frames
        ):
            raise ValueError("Supply a matching 30 fps portrait matte for this take")
        return mask


def picture_filter(shot, stream, graph, frames, final):
    base = f"fps=30,{graph},trim=end_frame={frames}"
    text = "ass=text.ass:shaping=complex,format=yuv420p"
    ordinary = ["-map", f"0:{stream}", "-vf", f"{base},{text}"]
    if not shot or not shot.get("track"):
        return ordinary, None
    track = Track.model_validate(shot["track"])
    mask = track.resolve(shot, frames)
    if track.confidence < 0.8:
        return ordinary, "Low tracking confidence. Static foreground text"
    size = "1080:1920" if final else "540:960"
    index = mask["streams"]["video"]["index"]
    # White preserves the untouched foreground. The same transform feeds both layers.
    filters = (
        f"[0:{stream}]{base},setpts=PTS-STARTPTS,format=gbrp,split[base][clean];"
        f"[base]{text},format=gbrp[type];"
        f"[2:{index}]setpts=PTS-STARTPTS,fps=30,scale={size},format=gray,format=gbrp[m];"
        "[type][clean][m]maskedmerge,format=yuv420p[out]"
    )
    return [
        *INPUT,
        "-i",
        mask["path"],
        "-filter_complex",
        filters,
        "-map",
        "[out]",
    ], "tracked matte"
