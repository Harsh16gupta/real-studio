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

## 2026-12-14 · 020 · Helper skipped and sprint handoff

- Requested OpenCode Go `opencode-go/muse-spark-1.3-contributor` with `high` by default and `xhigh` for difficult cases. Both variants were listed. The catalog supplied no account allowance or paid-fallback guarantee. A public-only isolated session was also unconfirmed. No dispatch, retries or substitute provider. Actual helper effort, cost, quality and implementation benchmark remain unmeasured.
- Applied the missing-entitlement path. All development, review and verification stayed local to the lead. For a future authorized pilot compare one synthetic missing-handle test against the local [picture tests](../tests/test_picture.py). Keep a missing provider or uncertain billing as a skip. Do not send prior conversation or production data.
- Final checks — lint, formatting and 89 tests passed. A separate clean environment passed all 89 without the optional speech package. The browser journey passed at 1360 and 390 px. Checked the final masked batch export and verified compressed video parity. The public change set contains no generated media, private production files, models, credentials or databases.
- Next — [005](../specs/005-preview.md) with a cleared original take, normal-speed listening and phone review. Continue [016](../specs/016-benchmark.md) only with usable originals. Keep provider, real-device, model-quality and artistic checks separate. 021–023 stay deferred.

### Verified implementation commits on main

- 001 · [Exercise real portrait media capabilities with private preflight](https://github.com/Harsh16gupta/real-studio/commit/c3923297594d3e090bf57572a14beed6da130c5f)
- 002 · [Index verified local media with source-specific permissions](https://github.com/Harsh16gupta/real-studio/commit/8c07473277028fa11732312ea5047acf33703dd1)
- 003 · [Preview vertical crops with rotation and reuse checks](https://github.com/Harsh16gupta/real-studio/commit/8c503415303d39c4668f47f76c7d61b240e3ddd3)
- 004 · [Resolve deterministic reel plans and enforce parent locks](https://github.com/Harsh16gupta/real-studio/commit/a018ced3aeb5440fe181d2eb5fc7f269cb7db77b)
- 005 · [Render verified Midnight previews and packet-matched silent masters](https://github.com/Harsh16gupta/real-studio/commit/7be3c0be7dc2ebe1b428ee1ea933cca3a9418d09)
- 007 · [Index editable local scenes and rank unused crop previews](https://github.com/Harsh16gupta/real-studio/commit/562a8d3a425ba1c0be1e8c647db7cb594f861e4f)
- 008 · [Shortlist attributed stock candidates with manual unapproved intake](https://github.com/Harsh16gupta/real-studio/commit/dd33577ffab57e18660a2a081ee0906e8c3b9d66)
- 009 · [Analyze local masters and audition sample-aligned excerpts](https://github.com/Harsh16gupta/real-studio/commit/d422eaf6d1f15fe7f6a5ca3ba389883cc8be102d)
- 010 · [Import multilingual cue tracks and preserve indexed corrections](https://github.com/Harsh16gupta/real-studio/commit/8d39675c14706d33bd78b75606e50b305833cde7)
- 011 · [Proof highlighted and masked type with independent alpha layers](https://github.com/Harsh16gupta/real-studio/commit/e9e1098fadc69e0cf8b3b9383f154dce2830fe65)
- 012 · [Keep music fixed across picture overrides, wipes and seam checks](https://github.com/Harsh16gupta/real-studio/commit/4ef8e69470bf24fd90901311cb521b17e7f44331)
- 013 · [Rank editable hold and response concepts on a shared excerpt](https://github.com/Harsh16gupta/real-studio/commit/45a4cdf0979704fb4aecc0feea1239ba282b2f50)
- 014 · [Persist resumable batch stages and recheck cached artifacts](https://github.com/Harsh16gupta/real-studio/commit/85350342c503d397fa18be64c2d5816b1ecd69e2)
- 015 · [Verify rendered text bounds and assemble private delivery packages](https://github.com/Harsh16gupta/real-studio/commit/494c428dff9be0fe97e898b5d8b707d9e48cdfc3)
- 016 · [Record private matched rehearsal checks and open artistic decisions](https://github.com/Harsh16gupta/real-studio/commit/ab73d8cadfbbb624598b079a1709a333866137a3)
- 017 · [Authenticate and resume private loopback uploads with verified intake](https://github.com/Harsh16gupta/real-studio/commit/4e75757989fcd461ee110986f821c7c1d9647776)
- 018 · [Connect private browser auditions, draft revisions and matched review](https://github.com/Harsh16gupta/real-studio/commit/4c9725bc20304e3845f8bf22a85f924b57ceed26)
- 019 · [Plan revision-bound campaign review queues without rendering](https://github.com/Harsh16gupta/real-studio/commit/8f113b0ca12b273dbc90181c6ecab96d7c518993)
- 014 · [Reuse lossless picture frames across type-only revisions](https://github.com/Harsh16gupta/real-studio/commit/de0c936e077739f0b4e1d527108d16666f5d78d5)
- 012 · [Support approved foreground mattes and tagged SDR conversion](https://github.com/Harsh16gupta/real-studio/commit/335700fdfe8dd41e8318ad4b67b580891b6be302)
- 010 · [Offer opt-in offline CPU word timing without overwriting lyrics](https://github.com/Harsh16gupta/real-studio/commit/2b9a5354dde7ded18c47796f604ac1810a4909c7)
- 018 · [Exercise real loopback journeys and detect capable PATH tools](https://github.com/Harsh16gupta/real-studio/commit/234d0aed68cc0ff7eb9a021a94557c428a58d6ba)

## 2026-12-14 · 014 · Portable font and cache checks

- Reproduced the Mac report on Fedora by exposing only Noto Serif through Fontconfig. The old lossless track test failed on its second revision because it also required Noto Sans.
- Changed the render test to vary type size and verify different preview hashes while reusing the picture and audio analysis. Added separate tests for a simulated font file update and refusal of a missing family. Documented macOS prerequisites. Production font validation is unchanged.
- Verification — `make check` passed lint, formatting and 91 tests with both normal and restricted font discovery. No helper used. The original Mac run passed preflight and 88 of 89 tests. Next — rerun the updated suite on macOS. The private 005 review remains open.

## 2026-12-14 · 017 · Handle occupied local ports

- Reserved the loopback socket before creating the session and passed that socket to Waitress. Busy ports now produce a recovery message without a code. `serve --port 0` selects an available port and uses it for both the browser URL and login checks.
- Verification — launched the CLI on Fedora using port 8788 and an automatically assigned port. Both served the page and accepted login. Duplicate starts failed cleanly without affecting either active server. `make check` passed lint, formatting and 93 tests. No helper used.
- Next — confirm startup on the Mac. Physical remote-device verification and the private 005 creative review remain open.

## 2026-12-14 · 017 and 018 · Simplify private imports and recover hidden songs

- Replaced the role, credit and clearance form with Add song and Add video. Kept reference uploads separate. Show file labels or numbered legacy entries, preserve edits on video import, and explain missing or short clips. Manual timing and styling controls open on demand.
- Indexed completed browser receipts by source ID and hash, including earlier transfers. Auditions, local timing suggestions and previews can use these sources without writing any approval or attribution. CLI plan validation, final rendering and delivery retain their approval checks.
- Verification — Fedora passed lint, formatting, 96 tests and JavaScript syntax checks. Headless Chrome at 1360 and 390 pixels exercised song-only playback, invalid timing, adding a video with lyrics in place, reference separation, two 540 × 960 drafts, reload, comparison and logout. Synthetic tests covered legacy receipt recovery and refused final renders for unapproved music and footage.
- No helper used. Included-only OpenCode Go usage remained unconfirmed. Next — check the updated library against the existing Mac workspace. Physical phone review and the private 005 creative review remain open.

## 2026-12-14 · V2 planning · Three engines and acceptance

- Recorded decisions D01–D08, defined 024–043, preserved existing IDs and the Sirhaana collection, and separated engineering progress from creative acceptance. Added private record boundaries, owner hook precedence, independent tracks and a held-out evaluation.
- Fedora baseline passed lint, formatting and 96 tests. Checked 137 local Markdown links, all 44 tracker IDs, dependency order and byte equality of the original collection section. Documentation only. No new engine has run.
- T3 listed OpenCode Go Muse Spark 1.3 Contributor with high and xhigh. Included-only usage and isolation were unconfirmed, so no helper ran. Next — align the session prompt, production instructions and two-host handoff with V2. Keep 005 and 016 open.

## 2026-12-14 · V2 tracker correction and Astra handoff

- The first planning push used grouped documents. The subsequent full run caught a failing index test. Restored one numbered file per spec and the existing dependency order without changing the tests. The three tracks remain visible above the index.
- Replaced the earlier Midnight sprint instructions with one resumable Astra prompt and documented clean main handoffs, host-specific checks and private storage. Reorganized the README around current capabilities and the V2 target.
- Fedora passed lint, formatting and 96 tests after correction. Verified 225 local links including anchors, all 44 numbered rows, dependency order and the original release section. No helper used. Mac execution remains unverified. Next — align newly generated production sheets with the hook decisions.

## 2026-12-14 · 000 · Hook decisions in production sheets

- Updated production requests and new song and reel sheets to capture hook priority, owner locks, intentional repeats and variations, including compositions built around type. Existing sheets remain untouched. These are planning aids only.
- Generated a synthetic song and reel in a temporary workspace, inspected both sheets and confirmed a second invocation kept them. Extended regression assertions. Fedora passed lint, formatting, 96 tests and 225 local link checks. No helper used. Native macOS and creative sign-off remain pending.
- Next — run prompts/continue.md in one Astra session. Establish shared fixtures, begin 024 and advance 027, 025, 033 and offline 031 in parallel where feasible. Keep the unseen song for 043.

## 2026-12-14 · 024 · Baseline and V2 records

Fedora baseline passed 96 tests. Focused contract and evidence checks passed, including changed, missing and mistimed inputs. All six private exports matched the recorded hashes and 30 fps frame counts. Inspected contact sheets, type events and edit recipes, saved observations and alternatives separately and rechecked all seven hashes. No listening or phone approval. Requested OpenCode Go Muse Spark 1.3 Contributor high or xhigh. Both listed, included usage, fallback controls and isolation unverified. No dispatch or substitute. Next implement 027/028 and 025 with offline 031 and 033. Fedora make check passed 98 tests.

## 2026-12-14 · 027 and 028 · Acoustic hook auditions

Fedora focused audio tests passed at 44.1 and 48 kHz, including exact trims, changed cues and duplicate quotes. Inspected a 25.5 s synthetic melody map. A global threshold split the repeats into different families. Local normalization grouped both and returned samples 840000–1190400. No helper. Listening and continuous-mix segmentation remain pending. Next exercise 025 and 026 alongside offline footage selection. Fedora make check passed 100 tests.

## 2026-12-14 · 025, 026, 031 and 032 · Private libraries

Fedora ran six focused intake and library tests. Interrupted a 100-entry import, resumed with two verified contents, 97 duplicates and one failure, then recovered the failed entry. Inspected a separate 8.5 s generated landscape through both roles. The reference observation and approved candidate have different IDs. No helper or live service. Next integrate 029/030 and 033–035 with the synthetic melody. Fedora make check passed 102 tests.

## 2026-12-14 · 029, 030, 033 and 035 · Joined private drafts

Fedora focused tests passed for project isolation, override, fallback, malformed copy, oversize type, deterministic rerender and paired audio. Generated original 25.5 s synthetic music and an 8.5 s layered landscape fixture privately. Song-only invocation chose samples 840000–1190400 at 48 kHz. Both 540 × 960 previews decoded to 219 frames with matching AAC. Inspected frames 0, 18, 104, 111, 150 and 218. Enlarged the small caption and replaced the repeated warm motif with a blue crescent. Compared held and rising emphasis, preserving earlier drafts. No helper, live sourcing, phone or listening review. Next add cue-relative motion and artifact critique. Fedora make check passed 104 tests.

## 2026-12-14 · 037–039 · Measured review and motion revisions

Three Fedora draft tests passed, covering corrupted media, zero budget, stopping, undo and unsupported requests. Both 7.3 s drafts measured −18.6 LUFS and −9.4 dB true peak. Inspected seam differences of 0.0023 and 0.0087 on 54 × 96 proxies. Rendered a held-word child with identical audio. No helper or listening sign-off. Next connect the private browser to draft generation and download. Fedora make check passed 105 tests.

## 2026-12-14 · 041 and 042 · Song-only browser preview

Fedora passed ten server tests, JavaScript syntax and make browser-check at 1360 and 390 px. A relative URL failed in the Playwright download assertion. Reading the resolved link fixed it. Verified automatic generation with a paused synthetic tone, manual trim, preview recovery, private download and logout. No helper. Physical device, cancellation and reviewed V2 masters remain pending. Next add lyric timing and verify release boundaries. Fedora make check passed 106 tests.

## 2026-12-14 · 034 · Timed line and word motion

Fedora ran four focused draft and choreography tests including a fractional clock, mixed-script fallback and pauses. Inspected synthetic frames 104–106 and 120. Frame 104 held a rest and the final word arrived at frame 105, then rose. No helper. No sung vocal, phone or language approval. Next exercise 042 with eligible synthetic material. Fedora make check passed 107 tests.

## 2026-12-14 · 042 · Reviewed private archive

Fedora passed three focused export and render tests. Rejected stale and incomplete sign-offs. Extracted two 1080 × 1920 fixture pairs at samples 7–66157, checked matching video hashes and silent stream absence. Inspected four covers, added a dark subtitle edge and checked the bright crossing again. Only synthetic review records, no helper. Next expand 035/036 and human review. Leave 043 held out. Fedora make check passed 108 tests.

## 2026-12-14 · 036 · Foreground occlusion

Four focused Fedora tests passed. Compared frames 5, 9 and 13 with a moving synthetic stripe and a low-confidence fallback. The stripe concealed successive letters while the fallback left the whole line readable. AAC matched. Rejected stale transforms, source and mask digests. No helper. Next improve subject tracking, phrase ranking on continuous mixes, reference interpretation and multi-shot direction. Keep 005, 016, 024 and 043 open. Fedora make check passed 109 tests.

## 2026-12-14 · 027 and 028 · Continuous mixes

Four focused Fedora tests passed including a continuous mix, weak evidence and prior serialization. Four pause entrances alone poorly represented the known master. The new read-only analysis proposed a 19.6 s take in a two-occurrence family before comparison with the six ranges. It overlaps an earlier cut but has different boundaries. No tuning to those times. Rechecked all original hashes and an earlier private review. No helper. Next improve 026 interpretation, 030 range and 035 multi-shot planning. Listening, rights, phone and 043 remain open. Fedora make check passed 111 tests.

## 2026-12-14 · 030 and 035 · Matched two-shot direction

Fedora focused tests compared hold, cut and split encodes with identical AAC. Rendered two independently generated landscape fixtures. Inspected frames 15, 104, 105, 106 and 218. The cut moved from sunset to moonlight on frame 105. A blank split-screen band after the turn weakened the ending. Revised the band into a warm phrase and blue answer and checked frames 32 and 116. No helper. Next develop 026 interpretation, broader direction and collection allocation. Matched human review remains open. Fedora make check passed 112 tests.

## 2026-12-14 · 037, 038 and 040 · Song-only review loop

Fedora ran five focused tests and make browser-check at 1360 and 390 px. With only the synthetic music ID supplied, the critic flagged the sunset-to-night replay and retained the first take. The split revision reduced the normalized frame difference from 0.1453 to 0.0068, with identical encoded audio and 219 frames. Inspected six samples of both selected drafts. No helper, human listening, physical device, creative approval or publication. Next expand 026 and 030 beyond coarse local observations and fixed premises, then 040 allocation. Keep 043 held out. Fedora make check passed 113 tests.

## 2026-12-14 · 026 · Complete-library retrieval and flash checks

Nine focused Fedora tests passed, including retrieval beyond 100 scenes, missing sources and removing a reference without affecting matching footage. Inspected proxy frames 2, 3, 4, 9 and 10. A flash at 300 ms stayed in the first shot and a sustained change at 1000 ms began the next. No helper. Next 030/040 creative allocation and wider reference evaluation. Keep 043 held out. Fedora make check passed 115 tests.

## 2026-12-14 · 040 · Hook-focused review order

Two focused Fedora tests covered eight choices on one lock, a 7/3 split from five available hooks, rejection, restart and duplicate handling. Those larger matrices used synthetic records. Four actual private candidates yielded three distinct selections with the same 350400 source samples and one reported shortage. No helper. Next deepen 026/030 reference-led direction and 040 generation, verify on Mac and pursue 005/016/024 human comparisons when eligible. Do not open the held-out song for development. Fedora make check passed 117 tests.
