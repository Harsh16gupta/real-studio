# 001 · Media preflight

**Objective and scope** — Report whether the local machine can inspect and render the baseline. No system changes or automatic downloads.

**Dependencies** — Foundation CLI, a candidate FFmpeg and FFprobe.

**Input and output** — Tool paths, workspace, requested fonts and export profile in. Human-readable results or JSON with check name, status, version and remedy out.

**Behavior** — Resolve explicit paths before local tools and PATH. Probe a temporary 30-frame portrait pattern with ASS text, H.264 and AAC. Decode it. Report optional acceleration separately. Clean up temporary files.

**Acceptance** — A missing encoder, unreadable workspace or failed decode returns nonzero and names the cause. CPU-only machines can pass. No secrets in output.

**Tests** — Simulate missing tools and misleading codec listings. Inspect a real frame with Devanagari, Gurmukhi and Latin, then verify dimensions, stream types and cleanup after failure.
