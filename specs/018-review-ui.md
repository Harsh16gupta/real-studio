# 018 · Audition and edit in a browser

**Objective and scope** — Build the smallest private review interface using the same plans as the CLI.

**Dependencies** — Specifications 005, 009, 017.

**Input and output** — A selected song, footage and timed lyrics yield playable candidate excerpts, duration controls, a draft and revision feedback.

**Behavior** — Offer auto, exact seconds and trim handles. Show preview status and failures. Compare two versions at the same music cue. Allow a shot swap or a type-only revision. Show saved Pinterest links separately. Provide private download links.

**Acceptance** — An owner can go from upload to preview, change one decision, refresh and recover the revision. Manual editing works without stock keys. The UI never accepts raw server paths.

**Tests** — Exercise a full synthetic song journey on desktop and mobile sizes. Test keyboard navigation, invalid timing, reconnect, revision conflict and refusal of unauthorized media access.
