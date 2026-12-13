# 020 · Optional development helper evaluation

**Objective and scope** — Evaluate a bounded coding assistant for small public tasks. Keep all production and development paths functional without it.

**Dependencies** — Specifications 000.

**Input and output** — A public spec excerpt, synthetic cases, acceptance checks and confirmed cost allowance yield a reviewed result and a short cost and quality note.

**Behavior** — Use the [model boundaries](../docs/architecture.md). Trial a test case or isolated UI component. Avoid inherited private chat and production assets. Request `high` effort by default or `xhigh` for a difficult bounded task. Cap retries. Never switch to paid fallback. Review and integrate in the parent only.

**Acceptance** — Record the requested model and effort, actual settings if observable, tests passed, issues caught, manual fixes and usage when observable. Disable delegation gracefully when unavailable. No service is required by the CLI.

**Tests** — Compare the same acceptance criteria with and without help. Simulate no entitlement or missing provider. A short review alone is not an implementation benchmark.
