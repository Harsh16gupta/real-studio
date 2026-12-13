# 028 · Hook selection and locks

**A · Music Intelligence** · [Tracker](README.md) · Depends on 027

Build on [009](009-excerpts.md) and [010](010-lyrics.md). Keep full-song analysis separate from campaign choices. See [shared records](../docs/architecture.md#v2-engine-contracts).

**Input** — Song map, optional owner direction, requested duration and versioned preferences. **Output** — Playable alternatives, a selection with priority, exact boundaries, provenance, reasons, confidence and unresolved choices. Preserve short and extended alternatives as separate revisions.

| Mode | Required behavior |
| --- | --- |
| Automatic | Compare self-contained phrases across the whole track. Usually recommend one primary and at most one secondary hook. Keep other candidates in reserve. Abstain when evidence is weak. |
| Owner-directed | Accept an exact range, a starting cue, quoted words or a natural description. Honor an unambiguous selection even when ranked lower. If a line repeats, offer the matching occurrences for confirmation. Preserve specified boundaries and distinguish inferred edges. |
| Collaborative | Audition candidates, accept, trim, reject or pin them. Keep accepted locks through regeneration until explicitly changed. |

Initial ranking hypothesis, out of 100 — memorability 20, emotional impact 20, lyrical relatability 15, vocal delivery 15, musical distinctiveness 10, opening 10, loop 5 and visual potential 5. Log evidence and missing factors. Avoid falsely precise scores for unavailable features. Evaluate against owner choices. A repeated chorus is one hook family. Never divide a song into equal slots or force a fixed duration.

**Checks** — A quiet owner-selected line beats a loud chorus. Two occurrences of a quoted line require disambiguation. Invalid locks report conflicts without clamping. A changed master requires revalidation. Test exact sample retention, overlapping alternatives, no lyrics, silence and ties. Compare ranked moments against Sirhaana only after recording independent predictions. Hand approved selections to 040.
