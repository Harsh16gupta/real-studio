"""Two independently cleared views, joined by a musical turn or a caption band."""

from .catalog import asset
from .inspiration import research
from .media import INPUT
from .selects import framing, geometry


def plan_response(shots, briefs, duration_ms, layout, query):
    if layout not in ("auto", "hold", "cut", "split"):
        raise ValueError("Choose auto, hold, cut or split")
    if layout == "hold":
        return briefs
    primary = next(iter(shots["candidates"]), None)
    options = research(query, duration_ms) if primary else {"candidates": [], "rejected": []}
    shots["rejected"].extend(options["rejected"])
    second = next((s for s in options["candidates"] if s["digest"] != primary["digest"]), None)
    if not second:
        if layout == "auto":
            return briefs
        raise ValueError("Two distinct verified takes are required")
    split = layout == "split"
    shots["candidates"] = [dict(primary, response=second, layout="split" if split else "cut")]
    brief = briefs[1].model_copy(
        update=dict(
            premise="Two clocks share one horizon."
            if split
            else "Time passes in a single breath.",
            shot=f"{briefs[1].shot} / {query}",
            turn="Answer the warm phrase in blue" if split else "Change places on the attack",
            type_intent="band" if split else "subtitle",
        )
    )
    return briefs[0], brief


def response_filter(shot, stream, graph, frames, turn, final):
    other = shot["response"]
    src = asset(other["id"], "footage")
    if (
        src["hash"] != other["digest"]
        or other["digest"] == shot["digest"]
        or round((other["end"] - other["start"]) * 30 / 1000) < frames
    ):
        raise ValueError("Stale or short response")
    w, h = (1080, 1920) if final else (540, 960)
    v = src["streams"]["video"]
    second = framing(geometry(v, other["anchor"]), w, h) + ",eq=contrast=1.04:saturation=0.93"
    cut = round(turn * 30 / 1000)
    split = shot["layout"] == "split"
    if not split and (shot["layout"] != "cut" or not 0 < cut < frames):
        raise ValueError("Invalid response layout or turn")
    lengths = (frames, frames) if split else (cut, frames - cut)
    layers = []
    for i, (index, filters) in enumerate(((f"0:{stream}", graph), (f"2:{v['index']}", second))):
        crop = f",crop={w}:{h * 7 // 16}:0:{h // 4}" if split else ""
        layers.append(
            f"[{index}]fps=30,{filters}{crop},trim=end_frame={lengths[i]},"
            f"setpts=PTS-STARTPTS,format=yuv420p[p{i}]"
        )
    if split:
        layers.append(f"[p0]pad={w}:{h * 9 // 16}:0:0:color=0x10121c[top]")
        join = "[top][p1]vstack=inputs=2:shortest=1"
    else:
        join = "[p0][p1]concat=n=2:v=1:a=0"
    layers.append(join + ",ass=text.ass:shaping=complex,format=yuv420p[out]")
    return [
        *INPUT,
        "-ss",
        str(other["start"] / 1000),
        "-i",
        src["path"],
        "-filter_complex",
        ";".join(layers),
        "-map",
        "[out]",
    ]
