# 007 · Scene catalog and search

**Objective and scope** — Find reusable shots in local, authorized material. Start with metadata and tags. Treat semantic similarity as an optional local enhancement.

**Dependencies** — Specifications 002, 003.

**Input and output** — Library IDs, scene thresholds, tags and search terms produce ranked scene ranges and reasons.

**Behavior** — Detect cuts on proxies. Merge flash errors manually. Store representative frames, palette, subject position, motion, emotional tags, crop detail and prior use. Allow editorial corrections. Group near duplicates without deleting files.

**Acceptance** — A search for unused, quiet mountain shots can filter by role and return source timecodes with a crop preview. Honor a manual split on rescan. Keep references separate and offer keyword search without model weights.

**Tests** — Use synthetic cuts, a flash, a duplicate encode and a reused scene. Test excluded roles, corrected boundaries, search without weights and stable ranking after restart.
