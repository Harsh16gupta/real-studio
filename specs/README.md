# Real Studio implementation tracker

[Run one Astra session](../prompts/continue.md) · [Roadmap](../docs/roadmap.md) · [Status and evidence](../docs/status.md) · [Decisions](../docs/decisions.md)

## V2 · Song-first production

**Start together** — Astra owns 024 and shared fixtures. Start A at 027, B at 025 and C at 033 with offline research in 031. Dependencies below specify the interfaces needed for integration. Independent fixture work can start sooner. Ready means scoped and unimplemented. Update individual rows as evidence arrives.

| ID | Track | Deliverable | Depends on | Status |
| --- | --- | --- | --- | --- |
| [024](024-benchmark.md) | Lead | Reconstruct the V1 baseline | Original collection | Ready |
| [025](creative-intelligence.md#025-bulk-inspiration-intake) | B | Bulk inspiration intake | 002, 017 | Ready |
| [026](creative-intelligence.md#026-reference-analysis-and-search) | B | Reference analysis and search | 025 | Planned |
| [027](music-intelligence.md#027-song-map) | A | Song map | 009, 010 | Ready |
| [028](music-intelligence.md#028-hook-selection-and-locks) | A | Hook selection and locks | 027 | Planned |
| [029](creative-intelligence.md#029-creative-memory) | B | Creative memory | 026 | Planned |
| [030](creative-intelligence.md#030-creative-director) | B | Creative director | 028, 029 | Planned |
| [031](visual-production.md#031-visual-research) | C | Visual research | 008 | Ready offline |
| [032](visual-production.md#032-shot-ranking-and-acquisition) | C | Shot ranking and acquisition | 007, 031 | Planned |
| [033](visual-production.md#033-typography-as-picture) | C | Typography as picture | 004, 011 | Ready |
| [034](visual-production.md#034-lyric-choreography) | C | Lyric choreography | 027, 033 | Planned |
| [035](visual-production.md#035-multi-layer-cinematic-timeline) | C | Multi-layer cinematic timeline | 012, 014, 032, 034 | Planned |
| [036](visual-production.md#036-subject-aware-motion) | C | Subject-aware motion | 035 | Planned |
| [037](integration.md#037-creative-critic) | Lead | Creative critic | 024, 030, 035 | Planned |
| [038](integration.md#038-bounded-revision) | Lead | Bounded revision | 037 | Planned |
| [039](integration.md#039-conversational-editing) | Lead | Conversational editing | 038 | Planned |
| [040](integration.md#040-hook-focused-collections) | Lead | Hook-focused collections | 028, 030, 035 | Planned |
| [041](integration.md#041-browser-experience) | Lead | Browser experience | 018, 039, 040 | Planned |
| [042](integration.md#042-private-delivery) | Lead | Private delivery | 015, 041 | Planned |
| [043](integration.md#043-blind-production-test) | Lead | Blind production test | 016 review, 024, 036, 038, 042 | Held out |

## Existing foundation and deferred work

| ID | Deliverable | Depends on | Status |
| --- | --- | --- | --- |
| [000](000-foundation.md) | Production planning foundation | — | Verified |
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

## How to update this file

Mark an unblocked item Ready, its current owner Active, or an unresolved dependency Blocked with a short reason in [status](../docs/status.md). Mark Verified only after the spec's checks and output review. Record evidence with the update. Separate offline, fixture, live and human review results. Deferred items are outside the first sprint. Partial progress never implies approval to publish.
