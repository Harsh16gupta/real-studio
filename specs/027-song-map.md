# 027 · Song map

**A · Music Intelligence** · [Tracker](README.md) · Depends on 009, 010

Build on [009](009-excerpts.md) and [010](010-lyrics.md). Keep full-song analysis separate from campaign choices. See [shared records](../docs/architecture.md#v2-engine-contracts).

**Input** — One indexed recording, optional corrected lyrics, supplied cues or stems. Decode once per verified source and analysis configuration. Map all events back to original samples.

**Output** — A versioned song map of vocal and instrumental spans, phrase edges, pauses, beats, repetitions, changes in energy, likely section boundaries, word or line cues and confidence. Keep recurring phrases grouped with every occurrence addressable. Mark inferred mood and emotional turns as interpretations with supporting timestamps.

**Behavior** — Preserve owner spelling, language and script. Support Hindi, Punjabi, English and Romanized cues. Evaluate local separation and alignment on bounded samples before adding dependencies. Without a model or stem retain acoustic features and explicit unknowns. No automatic model download.

**Checks** — Use synthetic quiet intros, repeated choruses of different loudness, a one-off bridge, continuous vocals, silence, a short file and 44.1/48 kHz masters. Verify repetition grouping, cue bounds, cache invalidation, sample mapping and correction retention. Inspect decoded auditions. Review uncertain vocal timing by ear before sign-off.
