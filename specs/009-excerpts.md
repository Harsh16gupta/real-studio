# 009 · Musical moments and duration

**Objective and scope** — Analyze a local master once and suggest self-contained musical moments. Keep manual in/out points available.

**Dependencies** — Specifications 002.

**Input and output** — Audio ID, optional duration and locked boundaries yield a waveform summary, beat and energy map, phrase markers, ranked excerpts and audition proxies.

**Behavior** — Use local audio features and pauses to propose different moments. Explain the entrance, change and ending. Respect exact duration where feasible. Report weak evidence and keep original sample offsets.

**Acceptance** — Auto mode offers up to three distinct playable candidates. An exact duration stays within one frame or returns a clear conflict. Locked manual boundaries survive regeneration.

**Tests** — Test a click track, quiet intro, sustained vocal, short master, silence and drift at 44.1 and 48 kHz. Listen to entries and exits on a permitted song.
