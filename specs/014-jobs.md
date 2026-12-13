# 014 · Caching, recovery and batch jobs

**Objective and scope** — Resume failed stages and process independent variants without duplicating analysis or exhausting the Fedora worker.

**Dependencies** — Specifications 005.

**Input and output** — A set of plans and stage requests yields a durable job record, per-stage status, artifacts and a reusable cache manifest.

**Behavior** — Key results by content, relevant settings, versions and input dependencies. Keep song analysis shared and immutable. Isolate scratch paths per job. Bound concurrent light work and serialize heavy work by default. Verify before atomic promotion.

**Acceptance** — A killed job resumes from its last verified stage. Corrupt cache entries are rebuilt. A font change invalidates text and downstream exports only. Never overwrite a previous approved master.

**Tests** — Simulate interruption, cancellation, full disk, two simultaneous requests for one stage and a changed font. Compare retained hashes, timing, peak memory and final frame count with a clean run.
