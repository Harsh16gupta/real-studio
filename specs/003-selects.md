# 003 · Vertical shot selection

**Objective and scope** — Help a director select one usable shot from local assets. Start with manual ranges and anchors.

**Dependencies** — 002 and FFmpeg.

**Input and output** — Asset IDs, candidate in/out points, anchor and target dimensions in. Private contact sheet, crop geometry and warnings out.

**Behavior** — Sample the start, middle and end. Apply display rotation first. Show the portrait crop with its retained source resolution, reuse history and clearance status. Permit deliberate wide framing.

**Acceptance** — A 1920 × 1080 landscape full-height crop warns about enlargement to 1080 × 1920. A portrait master fills the frame without stretching. References stay separate.

**Tests** — Use portrait, landscape, rotated and letterboxed cases. Inspect a moving subject near an edge. Reject reversed or out-of-bounds intervals.
