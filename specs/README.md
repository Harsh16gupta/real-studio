# Real Studio implementation tracker

[Run one Astra session](../prompts/continue.md) · [Sync hosts](../docs/development.md) · [Roadmap](../docs/roadmap.md) · [Status and evidence](../docs/status.md) · [Decisions](../docs/decisions.md)

## V2 · Song-first production

**Start together** — Astra owns 024 and shared fixtures. Start A at 027, B at 025 and C at 033 with offline research in 031. Dependencies below specify the interfaces needed for integration. Independent fixture work can start sooner. Ready means scoped and unimplemented. Update individual rows as evidence arrives.

| Track | First work | Follow-through |
| --- | --- | --- |
| A · Music | [027 song map](027-song-map.md) | [028 hook selection](028-hook-selection-and-locks.md) |
| B · Creative | [025 inspiration intake](025-bulk-inspiration-intake.md) | 026, 029, 030 |
| C · Visual | [033 typography](033-typography-as-picture.md) and [031 research](031-visual-research.md) | 032, 034–036 |
| Lead · Integration | [024 baseline](024-benchmark.md) and shared records | 037–043 |

## Specifications in dependency order

000–020 cover the existing foundation. 021–023 remain deferred. The V2 build starts at 024. The lead owns the original collection review and the held-out evaluation.

| ID | Deliverable | Depends on | Status |
| --- | --- | --- | --- |
| [000](000-foundation.md) | Production planning foundation | — | Verified with hook-aware planning sheets |
| [001](001-preflight.md) | Media preflight | 000 | Verified locally |
| [002](002-intake.md) | Private local intake | 001 | Verified locally |
| [003](003-selects.md) | Vertical shot selection | 002 | Verified locally |
| [004](004-plan.md) | Editable reel plan | 002 | Verified locally |
| [005](005-preview.md) | One Midnight draft | 001, 003, 004 | Technical checks passed, phone and real footage pending |
| [006](006-pinterest.md) | Pinterest references | 000 | Offline verified, live pending |
| [007](007-library.md) | Scene catalog and search | 002, 003 | Verified locally |
| [008](008-stock.md) | Optional stock search | 002, 003 | Fixtures passed, live pending |
| [009](009-excerpts.md) | Musical moments and duration | 002 | Technical checks passed, listening pending |
| [010](010-lyrics.md) | Editable multilingual lyric cues | 002, 009 | Imports and local CPU proposals tested, listening pending |
| [011](011-typography.md) | Advanced lyric motion | 005 | ASS layers tested, approval pending |
| [012](012-picture.md) | Continuity, transitions and grade | 005 | Wipes and matte tested, subject review pending |
| [013](013-direction.md) | Creative variations and overrides | 004, 007, 009 | Local proposals tested, creative review pending |
| [014](014-jobs.md) | Caching, recovery and batch jobs | 005 | Verified picture reuse with Noto Serif alone |
| [015](015-delivery.md) | Review and delivery package | 005 | Private archive tested, review pending |
| [016](016-benchmark.md) | Sirhaana v2 creative benchmark | 011, 012, 015 | Rehearsed only, creative acceptance pending |
| [017](017-private-access.md) | Private studio and remote intake | 002 | Loopback API and port selection tested, device pending |
| [018](018-review-ui.md) | Audition and edit in a browser | 005, 009, 017 | Private imports and drafts tested at desktop and phone widths, device pending |
| [019](019-campaign.md) | Multi-song catalog and campaigns | 013, 014, 015, 016 | Synthetic matrix tested, rollout pending 016 |
| [020](020-helper.md) | Optional development helper evaluation | 000 | Blocked on entitlement and isolation |
| [021](021-discovery.md) | Trend and reference discovery | 007 | Deferred |
| [022](022-publication.md) | Optional publication handoff | 015, 019 | Deferred |
| [023](023-analytics.md) | Performance review | 019 | Deferred |
| [024](024-benchmark.md) | Lead · Reconstruct the V1 baseline | — | Active · six originals reconciled, playback pending |
| [025](025-bulk-inspiration-intake.md) | B · Bulk inspiration intake | 002, 017 | Active · 100-file local restart tested |
| [026](026-reference-analysis-and-search.md) | B · Reference analysis and search | 025 | Active · full-library time search and flash handling |
| [027](027-song-map.md) | A · Song map | 009, 010 | Active · continuous onset comparison and cues |
| [028](028-hook-selection-and-locks.md) | A · Hook selection and locks | 027 | Active · independent audition pending listening |
| [029](029-creative-memory.md) | B · Creative memory | 026 | Active · scoped feedback |
| [030](030-creative-director.md) | B · Creative director | 028, 029 | Active · local editorial and landscape premises |
| [031](031-visual-research.md) | C · Visual research | 008 | Active · local tag search |
| [032](032-shot-ranking-and-acquisition.md) | C · Shot ranking and acquisition | 007, 031 | Active · approved takes and handle checks |
| [033](033-typography-as-picture.md) | C · Typography as picture | 004, 011 | Active · editorial hold and rise rendered |
| [034](034-lyric-choreography.md) | C · Lyric choreography | 027, 033 | Active · timed words, rests and line fallback |
| [035](035-multi-layer-cinematic-timeline.md) | C · Multi-layer cinematic timeline | 012, 014, 032, 034 | Active · hold, response cut and split verified |
| [036](036-subject-aware-motion.md) | C · Subject-aware motion | 035 | Active · supplied matte and fallback verified |
| [037](037-creative-critic.md) | Lead · Creative critic | 024, 030, 035 | Active · automatic measured reviews |
| [038](038-bounded-revision.md) | Lead · Bounded revision | 037 | Active · one automatic retry and scoped edits |
| [039](039-conversational-editing.md) | Lead · Conversational editing | 038 | Active · two motion requests and undo |
| [040](040-hook-focused-collections.md) | Lead · Hook-focused collections | 028, 030, 035 | Active · matched previews with retained first take |
| [041](041-browser-experience.md) | Lead · Browser experience | 018, 039, 040 | Active · authenticated song-only previews |
| [042](042-private-delivery.md) | Lead · Private delivery | 015, 041 | Active · reviewed CLI ZIP tested with synthetic sign-offs |
| [043](043-blind-production-test.md) | Lead · Blind production test | 016, 024, 036, 038, 042 | Held out |

## How to update this file

Mark an unblocked item Ready, its current owner Active, or an unresolved dependency Blocked with a short reason in [status](../docs/status.md). Mark Verified only after the spec's checks and output review. Record evidence with the update. Separate offline, fixture, live and human review results. Deferred items are outside the first sprint. Partial progress never implies approval to publish.
