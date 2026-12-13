"""Read-only comparison against separately recorded production evidence."""

from fractions import Fraction

from .media import digest, probe


def inspect_edit(master, master_hash, edit, edit_hash, duration_ms):
    def mismatch():
        for label, path, key in (("master", master, master_hash), ("edit", edit, edit_hash)):
            if not path.is_file():
                return f"{label} missing"
            if digest(path) != key:
                return f"{label} changed"
        return None

    if problem := mismatch():
        return {"state": problem}
    video = next(s for s in probe(edit)["streams"] if s["codec_type"] == "video")
    frames = int(video["nb_frames"])
    fps = Fraction(video["avg_frame_rate"])
    matches = fps == 30 and frames * 1000 == duration_ms * fps
    return dict(
        state=mismatch() or ("matched" if matches else "timing mismatch"),
        frames=frames,
        fps=str(fps),
    )
