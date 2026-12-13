# 010 · Editable multilingual lyric cues

**Objective and scope** — Produce correctable line, word and optional syllable timing without requiring a transcription service.

**Dependencies** — Specifications 002, 009.

**Input and output** — Master, optional artist text, timed file or vocal stem and language preference yield versioned cues, source labels and a correction list.

**Behavior** — Prefer supplied text for spelling. Import LRC and SRT, preserve original script alongside Roman text, and align to the exact master. Evaluate CPU transcription separately. Keep uncertain words visible. Make stem separation optional.

**Acceptance** — Editors can correct one line without losing neighboring edits. Cues are chronological, fit the selected source and retain intentional rests. Missing models leave manual or imported timing usable.

**Tests** — Use original synthetic text with Hinglish, Devanagari and Gurmukhi, repeated choruses and a shifted stem. Check line-only mode, correction persistence and audible onset drift against hand marks.
