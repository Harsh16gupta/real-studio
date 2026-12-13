"""Build editable alternatives from an approved excerpt and human action tags."""

import tomllib
from pathlib import Path

from .catalog import asset
from .plan import Plan, fingerprint, snapshot, store_json, validate
from .scenes import search
from .workspace import private_path


def look(name):
    defaults = tomllib.loads(
        (Path(__file__).resolve().parents[2] / "configs/styles.toml").read_text()
    )
    if name not in defaults:
        raise ValueError("Unknown style")
    row = defaults[name]
    return dict(
        font=row["font"],
        size=row["size_px"],
        color=row["text"],
        accent=row["accent"],
        y=row["anchor_y"],
        grade="midnight" if name == "midnight" else "neutral",
    )


def choose(query, length, exclude, manual=None):
    if manual:
        src = asset(manual, "footage")
        rows = [
            dict(id=manual, start=0, end=src["streams"]["video"]["ms"], anchor=0.5, reuse=[])
        ]
    else:
        rows = search(query, limit=100)
    for row in rows:
        if row["end"] - row["start"] >= length:
            src = asset(row["id"], "footage")
            if src["hash"] not in exclude:
                return row, src["hash"]
    raise ValueError(f"No distinct approved scene long enough for {query}")


def treatments(
    revision: str,
    opening: str,
    answer: str,
    turn: int,
    style: str | None = None,
    hero: str | None = None,
    reply: str | None = None,
    technique: str = "",
):
    """Compare a sustained portrait with an action and response on identical music."""
    base = snapshot(revision)["plan"]
    plan = Plan.model_validate(base)
    if "shots" in plan.locks or (style and "style" in plan.locks):
        raise ValueError("Locked parent decisions conflict with proposed changes")
    if not opening.strip() or not answer.strip() or not 0 < turn < plan.length:
        raise ValueError("Supply action tags and a musical turn inside the excerpt")
    one, key = choose(opening, plan.length, set(), hero)
    two, _ = choose(answer, plan.length - turn, {key}, reply)

    def shot(row, start, end):
        return dict(asset=row["id"], source=row["start"], x=row["anchor"], start=start, end=end)

    result = []
    for kind, shots in [
        ("hold", [shot(one, 0, plan.length)]),
        ("response", [shot(one, 0, turn), shot(two, turn, plan.length)]),
    ]:
        data = dict(base, parent=revision, shots=shots)
        if style:
            data["style"] = look(style)
        path = private_path("productions", "concepts", fingerprint(data) + ".json")
        store_json(path, data)
        output = validate(path)
        hold = kind == "hold"
        result.append(
            dict(
                format=kind,
                style=style or "inherited",
                opening=opening,
                turn_ms=turn,
                change="Stay on the gesture through the accent" if hold else answer,
                ending=f"Hold {opening} to the release" if hold else f"Resolve on {answer}",
                technique=technique,
                shared_opening=True,
                edit=str(path),
                revision=output["revision"],
                score=1 if hold else (0 if two["reuse"] else 2),
            )
        )
    result.sort(key=lambda item: -item["score"])
    store_json(
        private_path("productions", "concepts", fingerprint(result) + ".decisions.json"),
        [dict(r, edit=str(r["edit"])) for r in result],
    )
    return result
