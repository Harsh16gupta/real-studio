# 002 · Private local intake

**Objective and scope** — Index an accessible audio, video or reference file locally. Remote uploads and provider search stay separate.

**Dependencies** — 001 and SQLite.

**Input and output** — Local path, role, origin, attribution, permission notes and optional managed-copy request in. Stable asset ID, hash, stream metadata and import result out.

**Behavior** — Default to indexing in place. Hash bytes once per import. Preserve multiple origins and roles without silently promoting a reference. Verify a managed copy before registering it.

**Acceptance** — Same bytes yield one content record. A reference cannot enter a production by matching a filename or hash. Missing evidence is visible. Originals survive interrupted work.

**Tests** — Cover Unicode names, duplicate content with different permissions, missing files, damaged streams and interrupted copies. Inspect the catalog and compare source hashes after import.
