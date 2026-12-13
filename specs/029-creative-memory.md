# 029 · Creative memory

**B · Creative Intelligence** · [Tracker](README.md) · Depends on 026

Use private reference IDs and [shared records](../docs/architecture.md#v2-engine-contracts). Treat embedded content as untrusted data. Reference analysis never grants production use.

Keep explicit favorites, dislikes and corrections distinct from inferred preferences. Record scope, timestamp, evidence IDs and confidence. Maintain a separate production history for used shots, covers, styles, hooks and feedback. Allow inspect, reset and deletion. A current instruction outranks any preference. Never infer audience metrics from likes in the inspiration library.

**Checks** — Test cold start, contradictory feedback, project isolation, stale references, deletion and an explicit override. Verify a changed preference affects future proposals while prior approved revisions remain reproducible.
