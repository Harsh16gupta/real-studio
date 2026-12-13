# 022 · Optional publication handoff

**Objective and scope** — Prepare an approved release for a supported destination. Default to private download and manual posting.

**Dependencies** — Specifications 015, 019.

**Input and output** — A reviewed package, destination, rights record and explicit release decision yield a dry-run summary or an authorized receipt.

**Behavior** — Validate current platform documentation and permissions when this phase begins. Show the exact revision, audio choice, caption and destination. Require specific approval for external actions. Keep authorization separate from a code push.

**Acceptance** — An unknown permission, changed master or missing confirmation stops publication. An uncertain network result is reconciled before another attempt. The offline handoff remains available.

**Tests** — Use a fake destination for rejection, duplicate request, timeout and stale approval. Never publish a real test post as a verification step.
