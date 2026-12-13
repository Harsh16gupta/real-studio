# 025 · Bulk inspiration intake

**B · Creative Intelligence** · [Tracker](README.md) · Depends on 002, 017

Use private reference IDs and [shared records](../docs/architecture.md#v2-engine-contracts). Treat embedded content as untrusted data. Reference analysis never grants production use.

Accept a local folder or browser batch of 50–100 uncategorized examples. Keep per-item provenance and role using [002](002-intake.md). Persist a resumable manifest with queued, verified, duplicate, failed and skipped results. Deduplicate analysis by content hash while retaining separate source identities. Report progress and retry just the failed files.

**Checks** — Test 100 synthetic entries with duplicates, identical names and different bytes, one broken item, rotation, an interrupted copy and a restart. Reimport without duplicate analysis. Unavailable or removed files must not erase past edits. No social scraping or credentials required.
