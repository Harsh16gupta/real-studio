# A · Music Intelligence

Build on [009](009-excerpts.md) and [010](010-lyrics.md). Keep full-song analysis separate from campaign choices. See [shared records](../docs/architecture.md#v2-engine-contracts).

## 027 Song map

**Input** — One indexed recording, optional corrected lyrics, supplied cues or stems. Decode once per verified source and analysis configuration. Map all events back to original samples.

**Output** — A versioned song map of vocal and instrumental spans, phrase edges, pauses, beats, repetitions, changes in energy, likely section boundaries, word or line cues and confidence. Keep recurring phrases grouped with every occurrence addressable. Mark inferred mood and emotional turns as interpretations with supporting timestamps.

**Behavior** — Preserve owner spelling, language and script. Support Hindi, Punjabi, English and Romanized cues. Evaluate local separation and alignment on bounded samples before adding dependencies. Without a model or stem retain acoustic features and explicit unknowns. No automatic model download.

**Checks** — Use synthetic quiet intros, repeated choruses of different loudness, a one-off bridge, continuous vocals, silence, a short file and 44.1/48 kHz masters. Verify repetition grouping, cue bounds, cache invalidation, sample mapping and correction retention. Inspect decoded auditions. Review uncertain vocal timing by ear before sign-off.

## 028 Hook selection and locks

**Input** — Song map, optional owner direction, requested duration and versioned preferences. **Output** — Playable alternatives, a selection with priority, exact boundaries, provenance, reasons, confidence and unresolved choices. Preserve short and extended alternatives as separate revisions.

| Mode | Required behavior |
| --- | --- |
| Automatic | Compare self-contained phrases across the whole track. Usually recommend one primary and at most one secondary hook. Keep other candidates in reserve. Abstain when evidence is weak. |
| Owner-directed | Accept an exact range, a starting cue, quoted words or a natural description. Honor an unambiguous selection even when ranked lower. If a line repeats, offer the matching occurrences for confirmation. Preserve specified boundaries and distinguish inferred edges. |
| Collaborative | Audition candidates, accept, trim, reject or pin them. Keep accepted locks through regeneration until explicitly changed. |

Initial ranking hypothesis, out of 100 — memorability 20, emotional impact 20, lyrical relatability 15, vocal delivery 15, musical distinctiveness 10, opening 10, loop 5 and visual potential 5. Log evidence and missing factors. Avoid falsely precise scores for unavailable features. Evaluate against owner choices. A repeated chorus is one hook family. Never divide a song into equal slots or force a fixed duration.

**Checks** — A quiet owner-selected line beats a loud chorus. Two occurrences of a quoted line require disambiguation. Invalid locks report conflicts without clamping. A changed master requires revalidation. Test exact sample retention, overlapping alternatives, no lyrics, silence and ties. Compare ranked moments against Sirhaana only after recording independent predictions. Hand approved selections to 040.
