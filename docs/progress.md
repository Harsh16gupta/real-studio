# Development progress

Append one entry per tested increment. Keep the latest state in [status](status.md) and dependencies in the [tracker](../specs/README.md). Keep private production notes in the workspace. Use the [history of this log](https://github.com/Harsh16gupta/real-studio/commits/main/docs/progress.md) to find the commits that added each entry.

## Baseline through 2026-12-14

- **000 · Verified.** [Planning CLI and production sheets](https://github.com/Harsh16gupta/real-studio/commit/104d01e) and [Fedora setup](https://github.com/Harsh16gupta/real-studio/commit/7f29fe8) passed 12 tests and a clean setup check.
- **006 · Partial.** [Pinterest tools](https://github.com/Harsh16gupta/real-studio/commit/6ff1149) passed offline and simulated API checks. An authorized board test remains open.
- **020 · Pilot.** Muse Spark 1.3 Contributor reviewed a synthetic brief. The request used low effort. This was a review only. Actual usage and a coding benchmark remain unverified.
- **Planning.** [24 tracked specs and sprint handoff](https://github.com/Harsh16gupta/real-studio/commit/7c8ccc0) passed the 29-test suite.

## 2026-12-14 · Astra handoff and helper effort

- Updated the [sprint prompt](../prompts/continue.md) and persistent instructions. Future Muse delegations default to high effort and can use extra-high for difficult work. No model was invoked to test those settings.
- Verification — `make check` passed lint, formatting and 29 tests, including documentation links and tracker dependencies.
- Open — live Pinterest access, helper allowance and a full helper coding evaluation. None blocks local media preflight.
- Next — [001 · Media preflight](../specs/001-preflight.md). Check actual tool capabilities with temporary inputs.

## Entry format

Use a dated heading with the spec ID and outcome. Record what changed, which checks ran and their results, any helper contribution and requested versus confirmed effort, remaining manual or live checks, blockers and the next action. Record usage only when observable. Link earlier evidence where helpful.

## 2026-12-14 · 001 · Media preflight

- Run `real-studio preflight --json` to exercise libass, libx264, AAC, probing and full decode. Use `--font` for each required family.
- `make check` passed 34 tests. Checked the 1080 × 1920 CPU export, preview script shaping in three scripts, simulated encode and decode failures and cleanup. Requested Muse high or xhigh for difficult work. Catalog supports both. No execution or usage confirmed because included-only billing and isolation could not be established.
- Acceleration is listed only. Instrument Serif is absent on the test host. Next — 002 · Implement private intake.

## 2026-12-14 · 002 · Private intake

- `intake` records one content hash and separate source IDs, permissions and attribution. `--copy` verifies a managed original.
- `make check` passed 38 tests. Inspected SQLite roles and compared source and copy SHA-256. Tested Unicode, repeats, interrupted copy, damaged and missing files. Local execution only.
- Evidence records are operator assertions. No live uploads. Next — 003 and 004 · Build contact sheets and validated plans. Music analysis can use the same IDs.

## 2026-12-14 · 003 · Vertical selects

- `select` produces three private frames, display-space crop, scale warning, clearance and prior use by hash.
- `make check` passed 41 tests. Inspected moving edge subject at 0, 2000 and 3966 ms on landscape and rotated 1080p fixtures. Fixed final-frame rounding after an empty seek. Local only.
- Black-border detection is advisory. Normalize non-square pixels before editing. Next — 004 · Validate immutable edit plans.

## 2026-12-14 · 004 · Immutable plans

- `validate` resolves a strict v1 plan, checks role, bounds, glyphs and parent locks, and saves a hash-addressed snapshot.
- `make check` passed 50 tests. Inspected a 120-frame snapshot, actual font version, both crops and three source hashes. Tested repeat validation, fractional fps, invalid fields, missing glyph, reference rejection and typography-only edits. Local only.
- The fixture explicitly selects Noto Serif. Font availability and licenses remain per production. Next — 005 · Render and compare a Midnight preview and final pair.

## 2026-12-14 · 005 · Midnight technical milestone

- `render` produces a 540 × 960 preview and optional 1080 × 1920 H.264 music and silent pair with private QA, ASS, tool versions and source offset.
- `make check` passed 52 tests. Checked fractional fps, forced failure recovery, synthetic cut frames 59 and 60, plus a private 549-frame lighting study. Both 18.300 s files decoded, matched compressed video hashes and had the expected audio presence. Local only.
- Illustrated study only. Live footage, normal-speed listening, lyric accuracy, phone review and creative approval remain open. Next — 007 · Index editable scene ranges and search them locally.

## 2026-12-14 · 007 · Private scene search

- `scan` indexes cuts, anchors, tags, representative colors, motion and crops. `search` separates references and ranks unused footage first.
- `make check` passed 54 tests. Inspected an edge crop, verified a manual boundary across CLI restarts, overlap exclusion, flash merging and similar encodes. Local only.
- 10 fps proxy, 10 minute input limit. Grouping uses visual similarity and needs editorial confirmation. Next — 008 · Check optional provider access and implement offline selection.

## 2026-12-14 · 008 · Optional footage candidates

- `stock` supports targeted Pexels and Pixabay shortlists and local file selection. No automated downloads or clearance.
- `make check` passed 60 tests. Checked a synthetic shortlist, missing key CLI failure, expiry, denial, rate limiting, malformed data and unapproved intake. Reviewed provider guidance linked in the command guide. Local only.
- Both adapters are fixture-tested. No live credentials, provider download or permission verification. Next — 009 · Analyze master audio and propose audition ranges.

## 2026-12-14 · 009 · Master analysis and auditions

- `moments` caches 50 ms RMS, onset and pause estimates and returns up to three ranked WAV auditions with sample offsets or an exact locked range.
- `make check` passed 64 tests. Checked silence, repeated clicks, sustain, conflicts, cached analysis and source-rate trims. A private 44.1 kHz master returned three 807030-sample candidates and an equal-length locked excerpt. Local only.
- Onsets estimate beats. Normal-speed listening and phrase judgments remain open. Next — 010 · Import and correct multilingual cue revisions.

## 2026-12-14 · 010 · Editable multilingual cues

- `cues` imports LRC, SRT or JSON in master time. Parent patches retain nearby text, rests, Roman alternatives and nested uncertainty.
- `make check` passed 67 tests. Inspected 33 imported draft cues and matched the selected excerpt timestamps. Tested repeated timestamps, alternate scripts, rest preservation, shifted timing and nested validation. Local only.
- No automatic transcription or separation. Vocal timing remains unconfirmed by ear. Next — 011 · Compare a stationary highlight and masked reveal on the same picture.

## 2026-12-14 · 011 · Independent type treatments

- `typeproof` compares an opening-word accent and a masked phrase at a shared frame. Two FFV1 alpha layers, clean preview and advisory safe-area checks are private.
- `make check` passed 69 tests. Compared 30 fps BGRA composites at 700 ms over a moving bright edge and dark field. Tested multiline shaping boundaries, alpha, missing glyphs and excess width. Local only.
- Remotion unavailable. Layer approval, phone playback and cross-backend resource comparison remain open. Next — 012 · Preserve timing across motion matches, wipes and loop checks.

## 2026-12-14 · 012 · Picture handles and seam review

- Shot picture overrides support end anchors, exposure, annotated match cuts and directional wipes. `loop` joins the preview tail and head.
- `make check` passed 71 tests. Inspected frames 9, 59, 60, 66, 71 and 72. A 12-frame wipe retained 120 total frames. Moving text to 69% cleared the crossing. Tested missing handles and HDR rejection. Local only.
- Directional wipes use a straight edge. Foreground masks, face and skin review and calibrated color matching remain open. Next — 013 · Propose distinct treatments on fixed music and respect locks.

## 2026-12-14 · 013 · Paired concepts

- `treatments` ranks a sustained shot and a response cut from scene tags or manual IDs, sharing the opening deliberately. Both produce editable plans and decision records.
- `make check` passed 73 tests. Compared two validated variants with a shared source offset and 120 frames, tested conflicting locks, missing selects, duplicate content and all five style mappings. Local only.
- Ranking uses prior use and tags. Action continuity and artistic preference need director review. Next — 014 · Add durable resumable batch jobs.

## 2026-12-14 · 014 · Resumable batch records

- `batch` serializes workers, validates stage hashes and resumes from saved preparation, analysis and output manifests. New exports always use unique directories.
- `make check` passed 76 tests. Simulated cancellation, failure, disk exhaustion, corrupt analysis, concurrent callers and a type-only change. Observed one 120-frame export and a cache hit, about 2.45 s and 183176 KiB child high-water mark. Local only.
- Picture caching covers decisions, not intermediate frames. Interrupted encodes restart that export. Worker lock applies to batch jobs in one workspace. Next — 015 · Build a private QA and review archive.

## 2026-12-14 · 015 · Private delivery archive

- `package` rechecks media, measures sound and visual holds and writes covers, replay, review, credits, a draft caption and checksums.
- `make check` passed 78 tests. Verified extracted file digests, inspected the center cover at 360 × 640, checked real libass alpha bounds and tested silence, truncation, a hold and checksum mismatch. Local only.
- Phone and creative sign-off pending. Missing catalog attribution remains visible. No publication. Next — 016 · Rehearse three matched comparisons with private material.

## 2026-12-14 · 016 · Private comparison rehearsal

- Three illustrated rehearsals and three child revisions use matched master intervals. Private review notes record timecoded differences against earlier edits.
- `make check` passed 78 tests. All six private previews decoded at 30 fps. Examined opening, middle and late samples for each comparison and retained originals. No helper or media publication.
- Rehearsals only. Original takes, handwritten treatment, performer mask, normal-speed audio, spelling, phone preference and creative sign-off remain pending. Next — 017 · Implement authenticated resumable intake and verify local failures.

## 2026-12-14 · 017 · Loopback transfer service

- `serve` provides a single-owner upload API with expiring sessions, bounded resumable chunks and verified intake receipts. No port is opened by default on installation.
- `make check` passed 81 tests. Inspected an authenticated synthetic transfer. Tested reconnect, duplicate chunks, invalid type, bad checksum, traversal, unauthorized requests and quota exhaustion. Fixed an unsupported 507 error mapping. Local only.
- Real remote device verification and independent security review remain pending. Keep local or use an authenticated private tunnel. Next — 018 · Build the private review and revision interface.

## 2026-12-14 · 018 · Owner review interface

- Private browser review connects uploads, waveform trimming, exact auditions, timed lines, type and shot revisions, feedback, matched comparison, links and downloads.
- `make check` passed 82 tests. Headless Chrome at 1360 and 390 px exercised keyboard sign-in, uploads, 2.5 s audition, two 540 × 960 drafts, refresh, comparison at 1 s and logout. API tests cover stale writes, invalid timing, path denial and unauthenticated playback. Local only.
- One shot per browser draft. Physical phone, remote tunnel and independent accessibility review remain open. Next — 019 · Exercise campaign planning with ten synthetic songs. Keep production rollout gated on 016.

## 2026-12-14 · 019 · Campaign planning rehearsal

- `campaign` groups ranked revision-specific decisions, repeated footage, hooks and covers, separating editorial and artist copy. No scheduling or rendering.
- `make check` passed 84 tests. Inspected ten distinct synthetic masters with colliding titles, one skipped, one pending permissions and seven repeat flags. A fresh process recovered the identical matrix. Tested withdrawn clearance and revision mismatch. Local only.
- Production rollout is gated on creative review of 016. The operator must verify the agreement and provide the cover hash. Next — 020 · Record the included-use gate and close the local sprint audit.

## 2026-12-14 · 014 · Reuse lossless picture frames

- Batch preview and final jobs now cache separately verified FFV1 picture tracks before type and audio. Edits can reuse the same graded frames.
- `make check` passed 85 tests. A two-shot 120-frame wipe took 2.24 s for picture preparation. A font-only revision reused those frames and completed the output stage in 0.29 s. The cached and direct compressed picture hashes matched. Added a fractional-rate corruption and recovery test. Local only.
- Lossless tracks use additional disk space. Interrupted stages restart at the last fully verified boundary. Next — 012 · Check foreground masks and transfer handling before handoff.

## 2026-12-14 · 012 · Foreground mattes and tagged SDR

- An approved 9:16 matte can drive a foreground wipe. Fully tagged supported SDR inputs use FFmpeg color conversion to BT.709. Unknown transfer remains an explicit assumption.
- `make check` passed 86 tests. Checked a moving curved edge at frames 59, 60, 64, 66, 69 and 72. The 120-frame edit retained its duration. Tested 25 fps tagged input mixed with 30 fps, matte permission rejection and the HDR remedy. Local only.
- Real face and skin, calibrated display and performer-mask approval remain open. Next — 020 · Close the included-use check and audit the public handoff.

## 2026-12-14 · 010 · Optional offline speech evaluation

- `transcribe` and the browser can propose uncertain line and word timings with a local faster-whisper model. No downloads at inference. Existing lyrics remain separate.
- `make check` passed 89 tests. Verified public Tiny files against a pinned upstream revision and ran offline CPU INT8 on synthetic speech and a permitted private excerpt. The model substituted a word and merged four sung lines into two. Chrome at both widths preserved existing text and accepted proposals into a blank field. No remote inference or helper.
- AI output needs word, language and onset correction. No supplied isolated vocal stem or listening sign-off. Next — 020 · Confirm the skip record and check the final handoff.

## 2026-12-14 · 018 · Reproducible browser journey

- `make browser-check` runs an isolated Chrome journey against Waitress. Media integration tests use working PATH tools when local binaries are absent.
- `make check` passed 89 tests locally and in a clean archive with PATH media tools, a fresh virtual environment, offline dependency cache and no optional speech package. `make browser-check` passed at 1360 and 390 px. The final masked 1080p batch produced 120 matched video frames. Local only.
- No real remote-device or human listening check. Chrome and media prerequisites are documented. Next — 020 · Record the blocked helper evaluation and provide the next review task.
