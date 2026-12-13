# 011 · Advanced lyric motion

**Objective and scope** — Turn the four typography decisions into reusable, independently rendered layers. Retain ASS for simple treatments.

**Dependencies** — Specifications 005.

**Input and output** — A validated plan with timed text, safe regions, style and font hashes produces two stills and a transparent motion preview.

**Behavior** — Apply [T1–T4](../docs/design-system.md). Compare stationary highlights and a masked phrase reveal on the same frames. Evaluate local Remotion for the overlay. Preserve script shaping, ligatures and intentional line breaks. Document how to reproduce the chosen option.

**Acceptance** — Changing type keeps audio and picture selections fixed. One approved motion layer composites without halos. Missing fonts are reported. An unavailable optional backend leaves the ASS path usable.

**Tests** — Inspect dark and bright frames, the start and end of a held note, mixed-script clusters, long lines and a subject crossing text. Compare native-fps playback and peak memory for both paths.
