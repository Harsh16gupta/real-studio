# Real Studio implementation tracker

**Next — [005 private review](../docs/status.md).** These are engineering tasks for the coding session. The owner supplies creative preferences, any needed access and final artistic review. [Resume in a new session](../prompts/continue.md).

The first end-to-end milestone is **001 → 002 → (003 and 004 in parallel) → 005**. It needs local inputs only. A one-day sprint is a timebox. Deliver a tested local edit first. Advanced typography, automation, the private website and campaigns have their own acceptance checks.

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

## Parallel work

After 002, scene selection, plan validation and music analysis can proceed independently once their data contracts agree. After 005, motion, picture, jobs and QA can use independent fixtures. Keep one integrator responsible for shared files, the tracker and pushes. Allow one heavy local job at a time. Continue local tasks if a provider is unavailable.
