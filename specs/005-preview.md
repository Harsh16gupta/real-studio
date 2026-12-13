# 005 · One Midnight draft

**Objective and scope** — Turn a validated local plan into a reviewable edit. Use supplied timing and an ASS baseline. No auto-selection or publishing.

**Dependencies** — 001, 003 and 004.

**Input and output** — Resolved plan, assets, font files and pinned tools in. Private preview, full-resolution music and silent MP4s, source offset and QA record out.

**Behavior** — Respect crop, timing, grade and locks. Burn the text once. On a final request remux the verified picture without audio. Write a new revision only after successful decode.

**Acceptance** — Preview is 540 × 960. Default master is 1080 × 1920 H.264 with 48 kHz AAC. Silent copy has matching video packets and no audio. Failed renders preserve prior revisions.

**Tests** — Inspect synthetic boundaries, missing glyphs, packet hashes and a forced failure. Review a permitted real clip for lyric attack, shadow detail and the loop on a phone. Record any review still pending.
