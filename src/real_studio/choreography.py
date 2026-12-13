"""Project corrected master cues onto a sample lock without splitting text clusters."""

from fractions import Fraction

from .hooks import cue_data


def project(lines, hook, rate, fps=Fraction(30)):
    result = []
    for line in lines:
        words = line.get("words", [])
        trusted = (
            words
            and not line.get("uncertain", True)
            and not any(w["uncertain"] for w in words)
            and " ".join(w["text"] for w in words) == line["text"]
        )
        for unit in words if trusted else [line]:
            a, b = (round(Fraction(unit[k] * rate, 1000)) for k in ("start", "end"))
            start, end = max(a, hook.start), min(b, hook.end)
            if start >= end:
                continue
            first, last = (round(Fraction(t - hook.start, rate) * fps) for t in (start, end))
            if last <= first:
                raise ValueError("Cue shorter than one visible frame")
            result.append(
                dict(
                    first=first,
                    last=last,
                    text=unit["text"],
                    word=bool(trusted),
                    clipped=(start, end) != (a, b),
                    uncertain=unit.get("uncertain", True),
                )
            )
    return result


def choreography(song, hook):
    hook.verify(song)
    if not song.cue_revision:
        return []
    data = cue_data(song.cue_revision, song.digest)
    events = project(data["lines"], hook, song.rate)
    if not events:
        raise ValueError("No supplied text inside hook")
    return events
