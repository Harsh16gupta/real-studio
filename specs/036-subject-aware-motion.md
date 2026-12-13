# 036 · Subject-aware motion

**C · Visual Production** · [Tracker](README.md) · Depends on 035

Use [shared records](../docs/architecture.md#v2-engine-contracts), the [design system](../docs/design-system.md) and existing render checks. A song must be enough to start. A missing footage provider must leave an original typography route available.

Use time-aligned mattes, tracking and occlusion for behind-subject type and environmental lettering. Keep transforms, confidence and overrides in the plan. On poor tracking, offer a visible static layout and report the downgrade.

**Checks** — Inspect thin edges, fast motion, scene cuts, re-entry, partial occlusion and drift. Reject mismatched masks and stale tracks after shot replacement. Test CPU-only fallback and retain real performer review separately.
