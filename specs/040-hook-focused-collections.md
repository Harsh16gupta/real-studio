# 040 · Hook-focused collections

**Integration and product acceptance** · [Tracker](README.md) · Depends on 028, 030, 035

Astra owns these cross-engine decisions. Use the [dependency table](README.md), [record contracts](../docs/architecture.md#v2-engine-contracts) and [quality rubric](../docs/design-system.md).

Allocate the requested number of variations across selected hook IDs. Default to the primary, add a secondary only with a reason, and use reserve sections only deliberately. Honor exact owner allocations. A single hook can carry the entire collection. Flag duplicate creative premises separately from intentional repeated audio. Schedule isolated variants with a shared read-only song map and one heavy worker.

**Checks** — Exercise eight reels on one locked hook, an explicit 7/3 split, one reel, a song with five good parts, insufficient distinct concepts, rejections and restart. Compare original source sample offsets for every locked version. Never fill a quota by slicing equal sections or relabeling duplicate drafts.
