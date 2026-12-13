# 004 · Editable reel plan

**Objective and scope** — Validate a single revision independently of rendering or AI.

**Dependencies** — 002, Pydantic and the song and edit sheets.

**Input and output** — Versioned JSON with master ID and offset, profile, shot intervals, crop, timed text, style and locks in. Resolved immutable snapshot or field-specific errors out.

**Behavior** — Use integer milliseconds, rational fps and exclusive ends. Resolve asset hashes and fonts, allow line-only timings and retain explicit overrides. Reject missing sources and inspiration-only shots. Record parent revision.

**Acceptance** — Revalidation produces the same snapshot for unchanged inputs. Audio and picture align to within one output frame. The original file is unchanged.

**Tests** — Round trip a synthetic plan. Reject gaps, invalid crop, unsupported schema, negative ranges and unapproved assets. Test non-integer fps, missing glyphs and one typography-only revision.
