# Continue Real Studio in a new session

Open the **Real Studio** checkout with the GitHub remote **Harsh16gupta/real-studio**. Paste the block below once. To work one spec at a time, append “Stop after the next verified spec.” To choose a specific task, append its ID and require its dependencies first.

```text
Build Real Studio from the tracked specifications in this repository. This is an implementation session. Aim for a focused one-day sprint with quality ahead of speed. Work through all feasible non-deferred specs, starting with the earliest unverified dependency of the first end-to-end milestone. Do not promise the entire roadmap in a day.

First verify the checkout, remote, main branch and working tree. If the old empty reel-studio checkout is open, use the sibling Real Studio checkout if its remote matches. Preserve local work. Fetch main and fast-forward only when safe. Read AGENTS.md, docs/status.md, specs/README.md and the relevant spec. Run make check. Report the current milestone and begin work without waiting for routine approvals.

Prioritize 001, 002, 003 and 004, then 005. Produce and inspect one complete local Midnight edit with matching music and silent exports. Use a synthetic fixture for automation and permitted local inputs for creative review. If the latter are unavailable, keep that check open. Continue other unblocked work. Use the tracker for the rest. Keep optional providers and external account access off the critical path.

Act as lead integrator. Implement and verify one coherent slice at a time. Spawn up to two independent helpers for disjoint work when useful, for example 003 and 004 after agreeing on 002's asset contract. Give each a bounded task, allowed files and tests. Use Muse Spark 1.3 Contributor via OpenCode Go (opencode-go/muse-spark-1.3-contributor) for small public-only or synthetic tasks when supported and covered by the included allowance. Use an isolated context with no private chat, media, lyrics, tokens or live provider responses. No extra spending or paid fallback. If unavailable, continue locally and record the limitation. One heavy encode or inference job at a time. Review every contribution yourself. Only the lead edits the tracker or pushes.

For every slice, test success and failure cases, run make check, inspect actual outputs, and update the spec status and docs/status.md with evidence and any blocker. Give a separate status for mocked and live checks. Stage only reviewed public files. Commit each tested increment, push to origin/main and confirm the remote commit. Never force-push or publish private media. On conflicts preserve work and report the exact blocker. Do not post to social platforms, publish releases or activate paid integrations.

After each increment continue to the next eligible slice. If the timebox or session ends, leave a clean handoff with verified commit links, completed checks, pending manual reviews, blockers and the exact next spec. Stop before deferred work unless separately requested.
```

The prompt guides an active coding session. It does not create a scheduled job. Independent helpers may finish out of order. A reviewed dependency and the tracker determine what can merge.
