"""Optional offline timing proposals. Never replace an artist or editor cue track."""

import fcntl
from importlib.metadata import version

from .catalog import asset
from .cues import save_cues
from .media import INPUT, digest, run, tool
from .workspace import check_id, private_path


def proposals(segments, start, end):
    result = []
    cursor = start
    for segment in segments:
        words = []
        for w in segment.words or []:
            a = max(cursor, start + round(w.start * 1000))
            b = min(end, start + round(w.end * 1000))
            if a < b and w.word.strip():
                words.append(dict(start=a, end=b, text=w.word.strip(), uncertain=True))
                cursor = b
        if words and segment.text.strip():
            result.append(
                dict(
                    start=words[0]["start"],
                    end=words[-1]["end"],
                    text=segment.text.strip(),
                    words=words,
                    uncertain=True,
                )
            )
    if not result:
        raise ValueError("No timed words detected. Use manual cues")
    return result


def transcribe(
    identifier: str,
    start: int = 0,
    end: int | None = None,
    language: str | None = None,
    model: str = "faster-whisper-tiny",
):
    """Propose uncertain word timing with a local CPU model, without downloads."""
    check_id(model)
    folder = private_path("models", model)
    paths = [
        private_path("models", model, f) for f in ("model.bin", "tokenizer.json", "config.json")
    ]
    if not all(p.is_file() for p in paths):
        raise ValueError("Missing local model. See the CLI guide or import cues")
    try:
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise ValueError("Install the optional speech extra or import cues") from exc
    src = asset(identifier, "music", preview=True)
    stream = src["streams"]["audio"]
    if end is None:
        end = stream["ms"]
    if not 0 <= start < end <= stream["ms"] or end - start > 600000:
        raise ValueError("Choose up to ten minutes within the music master")
    worker = private_path("cache", "worker.lock")
    worker.parent.mkdir(exist_ok=True, parents=True)
    with worker.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        pcm = run(
            tool("ffmpeg"),
            "-v",
            "error",
            *INPUT,
            "-i",
            src["path"],
            "-map",
            f"0:{stream['index']}",
            "-af",
            f"atrim=start={start / 1000}:end={end / 1000}",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "f32le",
            "-",
        )
        engine = WhisperModel(
            str(folder),
            device="cpu",
            compute_type="int8",
            cpu_threads=3,
            num_workers=1,
            local_files_only=True,
        )
        segments, info = engine.transcribe(
            np.frombuffer(pcm, dtype="<f4"),
            language=language,
            word_timestamps=True,
            beam_size=3,
            condition_on_previous_text=False,
        )
        rows = proposals(segments, start, end)
    source = dict(
        engine="faster-whisper",
        version=version("faster-whisper"),
        model=model,
        files={p.name: digest(p) for p in paths},
        compute="cpu-int8",
        start=start,
        end=end,
    )
    return save_cues(rows, src, info.language, source)
