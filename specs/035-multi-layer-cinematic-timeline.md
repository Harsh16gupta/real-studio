# 035 · Multi-layer cinematic timeline

**C · Visual Production** · [Tracker](README.md) · Depends on 012, 014, 032, 034

Use [shared records](../docs/architecture.md#v2-engine-contracts), the [design system](../docs/design-system.md) and existing render checks. A song must be enough to start. A missing footage provider must leave an original typography route available.

Compose verified shots, generated graphics and separate text layers on the same clock. Support holds, cuts, split screens, reframing, speed changes, transitions, grade and an intentional loop. Preserve absolute frame mapping. Reject invalid overlaps and inadequate handles. Keep render deterministic and offline. Reuse [014](014-jobs.md) caches.

**Checks** — Compare a sustained shot, a two-shot story and a split screen at the same hook. Inspect the first, busiest, cut-adjacent and final frames. Test VFR input, rotation, SDR assumptions, missing frames, failed jobs and repeat renders. Verify music stays at original speed with source clip audio excluded.
