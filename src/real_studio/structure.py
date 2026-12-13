"""Find recurring entrances and local releases inside long, unbroken mixes."""

import math

from .audio import STEP


def contour(values):
    mean = sum(values) / len(values)
    length = math.sqrt(sum((v - mean) ** 2 for v in values))
    return [(v - mean) / length for v in values] if length else [0.0] * len(values)


def entrances(data, lo, hi):
    """Compare four-second onset neighborhoods. Cap work on very dense masters."""
    energy = data["energy"]
    density = data["crossings"]
    spans = []
    for ms in data["beats"]:
        i = ms // STEP
        if i < lo or i + 120 > hi:
            continue
        before = energy[max(lo, i - 5) : i]
        attack = max(energy[i : i + 4])
        lift = attack - sum(before) / max(1, len(before))
        if lift < max(0.002, attack * 0.25):
            continue
        spans.append((i, lift))
    selected = sorted(sorted(spans, key=lambda p: -p[1])[:512])
    signatures = {}
    for i, _ in selected:

        def bins(series, start=i):
            return contour([sum(series[j : j + 5]) for j in range(start, start + 80, 5)])

        signatures[i] = bins(energy) + bins(density)
    matches = {}
    for n, (i, _) in enumerate(selected):
        for j, _ in selected[:n]:
            if i - j < 120:
                continue
            similarity = math.sumprod(signatures[i], signatures[j]) / 2
            if similarity >= 0.82 and similarity > matches.get(i, (0, None))[0]:
                matches[i] = (similarity, j)
    return selected, matches


def continuous(data, start, end):
    """Propose overlapping takes ending at energy troughs. Never tile a song."""
    energy = data["energy"]
    lo = start // STEP
    hi = min(end // STEP, len(energy))
    selected, matches = entrances(data, lo, hi)
    if len(selected) < 2:
        return []
    rows = []
    for i, lift in selected:
        # Prefer a breath before the next attack and enough time for a turn.
        exits = [j for j, _ in selected if i + 120 <= j <= i + 480]
        if 120 <= hi - i <= 480:
            exits.append(hi)
        if not exits:
            continue

        def loss(j, origin=i):
            return sum(energy[j - 5 : j]) / 5 / (j - origin) ** 0.5

        stop = min(exits, key=loss)
        score, other = matches.get(i, (0, None))
        rows.append(
            dict(
                start=i * STEP,
                end=stop * STEP,
                text="",
                lift=lift,
                match=other * STEP if other is not None else None,
                similarity=score,
            )
        )
    return rows
