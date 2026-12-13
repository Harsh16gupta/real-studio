# C · Visual Production

Use [shared records](../docs/architecture.md#v2-engine-contracts), the [design system](../docs/design-system.md) and existing render checks. A song must be enough to start. A missing footage provider must leave an original typography route available.

## 031 Visual research

Translate a shot requirement into queries for subject, action, lens movement, light and composition. Search the private production library first, then authorized provider adapters from [008](008-stock.md). Use bounded targeted requests, respect provider access and retention rules, and record candidate source, creator, terms, date and available formats. Inspect permitted proxies before selecting an original. Keep acquisition, eligibility and publication separate.

**Checks** — Simulate missing credentials, throttling, revoked access, duplicates, expired URLs and empty results. Never send private lyrics, frames or identifiers to search providers. Test a fully offline run and mark live acquisition pending until verified. No paid or unapproved fallback.

## 032 Shot ranking and acquisition

Inspect actual motion across each candidate. Rank precise usable ranges by semantic match, continuity, crop, duration, resolution, space for type and prior use. Report rejection reasons and alternatives. Recheck source identity, evidence and digest on intake. Acquire only where authorized. Return a verified shot list or an explicit gap with a replacement concept.

**Checks** — Reject wrong action despite a matching title, a clipped face, a short handle, unknown usage, a changed download and an inspiration-only ID. Compare three frames plus motion from the selected range. Test a failed provider with a local fallback and a type-only fallback.

## 033 Typography as picture

Support an original generated canvas without a video asset. Extend the versioned plan explicitly while retaining v1 reads. Record layout, font digest, script, hierarchy, keyframes, color, texture, seed, safe area and renderer version. Start with a fully rendered editorial hold and kinetic emphasis using synthetic text. Compare local rendering options for shaping, license, memory and reproducibility before adopting another runtime.

| Design family | Treatments to prove |
| --- | --- |
| Editorial | Cinematic serif, oversized editorial, minimal microtype, film subtitles, mixed-font emphasis |
| Expressive | Handwritten diary, kinetic typography, word-by-word reveal, animated handwriting, collage |
| Script and space | Bilingual composition, Devanagari poetry, Gurmukhi editorial, subject masking, environmental lettering |

**Checks** — Track each treatment separately with actual stills and motion samples. A preset name alone earns no coverage. Test long words, missing glyphs, conjuncts, overscan, contrast and deterministic rerender. A clean workspace must produce a type-only preview with no footage or provider. Advanced masking depends on 036.

## 034 Lyric choreography

Convert master cues to hook-relative motion. Preserve verified spelling, clusters and user timing. Place emphasis against vocal attacks and releases. Support per-word motion, held phrases, deliberate rests and bilingual layouts. Fall back to line timing when word evidence is weak. Distinguish authored captions from transcription.

**Checks** — Inspect before, on and after a cue at native frame rate. Verify fractional frame rates, clipped boundary words, mixed scripts, a long pause and corrected text. A type-only change must preserve music offsets and unrelated picture layers. Keep listening and language review explicit.

## 035 Multi-layer cinematic timeline

Compose verified shots, generated graphics and separate text layers on the same clock. Support holds, cuts, split screens, reframing, speed changes, transitions, grade and an intentional loop. Preserve absolute frame mapping. Reject invalid overlaps and inadequate handles. Keep render deterministic and offline. Reuse [014](014-jobs.md) caches.

**Checks** — Compare a sustained shot, a two-shot story and a split screen at the same hook. Inspect the first, busiest, cut-adjacent and final frames. Test VFR input, rotation, SDR assumptions, missing frames, failed jobs and repeat renders. Verify music stays at original speed with source clip audio excluded.

## 036 Subject-aware motion

Use time-aligned mattes, tracking and occlusion for behind-subject type and environmental lettering. Keep transforms, confidence and overrides in the plan. On poor tracking, offer a visible static layout and report the downgrade.

**Checks** — Inspect thin edges, fast motion, scene cuts, re-entry, partial occlusion and drift. Reject mismatched masks and stale tracks after shot replacement. Test CPU-only fallback and retain real performer review separately.
