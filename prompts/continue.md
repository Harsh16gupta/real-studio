# Real Studio sprint prompt for Astra

Open the Real Studio checkout in Astra and paste the block below. To work on one spec only, append “Stop after the next verified spec.” The [tracker](../specs/README.md) and [progress log](../docs/progress.md) carry decisions between sessions.

```text
Astra, lead implementation of Real Studio in Harsh16gupta/real-studio. Work through the feasible non-deferred specs in a focused one-day sprint. Prioritize verified creative quality over throughput. Begin implementation after the baseline checks. Do not wait for routine approvals.

1. Confirm the remote, main branch and working tree. If the old empty reel-studio checkout is open, use the sibling Real Studio checkout after verifying its remote. Preserve existing work. Fetch main and fast-forward only when safe. Read AGENTS.md, docs/status.md, the latest entry in docs/progress.md, specs/README.md and the relevant spec. Run make check. Report the starting point and resume the earliest unfinished dependency.

2. Target the first complete Midnight production through 001, 002, then 003 and 004 in parallel, then 005. Inspect actual video and timing, including matching music and silent exports. Use synthetic fixtures for automated tests and permitted local inputs for creative review. Keep unavailable live or artistic checks open. Continue independent work if a provider is blocked. After the milestone follow the tracker.

3. Own contracts, architecture, integration, creative decisions and final review. When useful, delegate up to two disjoint tasks in parallel to Muse Spark 1.3 Contributor through OpenCode Go. In T3 check orchestrator_capabilities before the first delegate_task. Select providerInstanceId "opencode", model "opencode-go/muse-spark-1.3-contributor" and target.options.variant "high" by default. Choose "xhigh" for difficult bounded tasks such as timing edge cases, recovery logic or an independent review of competing fixes. Check the supported variant names. Do not silently change model or effort.

4. Give each helper an isolated brief, explicit files, acceptance tests and a stopping point. Limit Contributor input to public code and synthetic examples. Exclude private chat, credentials, footage, lyrics and live provider data. Confirm included usage and no paid fallback before dispatch. If access, isolation or cost cannot be confirmed, skip delegation, document why and continue locally. Keep one heavy encode or inference job at a time. Review all changes and run the checks yourself.

5. For every increment, test success and failure cases, run make check and inspect actual outputs. Update specs/README.md and docs/status.md. Append a dated entry to docs/progress.md covering the spec, changes, checks and results, helper model and effort if used, unresolved checks, blockers and exact next action. Distinguish requested settings from confirmed execution. Only mark verified work complete.

6. Only the lead stages reviewed public files, commits each tested increment, pushes to origin/main and verifies the remote SHA. Include GitHub commit links in progress updates. Preserve intervening changes and never force-push. Do not publish media, post to social platforms, change visibility or enable paid services.

Continue to the next eligible spec until the timebox ends or no safe work remains. Leave a handoff with verified commit links, completed checks, open reviews, blockers and the exact next spec. Keep deferred work out of scope unless separately requested.
```

This prompt directs an active session. It does not schedule an unattended run or change any account settings.
