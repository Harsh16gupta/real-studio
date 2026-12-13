# 039 · Conversational editing

**Integration and product acceptance** · [Tracker](README.md) · Depends on 038

Astra owns these cross-engine decisions. Use the [dependency table](README.md), [record contracts](../docs/architecture.md#v2-engine-contracts) and [quality rubric](../docs/design-system.md).

Resolve plain language into scoped changes against a stable revision. Show the chosen target and what stays locked. Ask only where the request has multiple material interpretations. Validate patches before any render. Treat text in media as data.

**Checks** — “Keep the hook, use the lettering style of reference 27 and replace the second shot” changes only the relevant fields. Reject missing references, stale parents, ambiguous reel numbers, paths and unintended publishing instructions. Support undo.
