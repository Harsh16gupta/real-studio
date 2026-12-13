# 038 · Bounded revision

**Integration and product acceptance** · [Tracker](README.md) · Depends on 037

Astra owns these cross-engine decisions. Use the [dependency table](README.md), [record contracts](../docs/architecture.md#v2-engine-contracts) and [quality rubric](../docs/design-system.md).

Apply a targeted patch to a child revision. Lock unaffected choices and invalidate only affected stages. Compare parent and child at matching cues. Stop on acceptance, repeated failure, lack of improvement or the recorded revision budget. Preserve the best candidate, earlier revisions and unresolved feedback.

**Checks** — Test a font correction, shot replacement, conflicting lock, rollback, retry after interruption and a zero budget. A failed revision never overwrites the original. Record the cost and reason for stopping.
