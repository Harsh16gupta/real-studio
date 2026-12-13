# Implement Real Studio V2 · Astra lead

Use **one GPT-6.3 Astra session** at the repository root. The same prompt starts or resumes development. Keep the engine work in that session, with optional bounded helpers. Use [production requests](production.md) separately for an actual song.

## Copy this prompt

```text
Astra, act as principal architect, creative director and sole integrator for Harsh16gupta/real-studio. Execute the V2 implementation instructions in prompts/continue.md in this checkout. Begin implementation now. Run Music Intelligence, Creative Intelligence and Visual Production as parallel tracks in one coordinated sprint. Work through every feasible dependency, verify actual outputs and push each small tested increment to main. Use Muse Spark 1.3 Contributor through OpenCode Go only under the included-only and isolation rules below. No paid fallback. Preserve private media, Sirhaana V1 and unrelated changes. Keep the next song unseen for the blind test. Do not stop for routine decisions.
```

## V2 implementation instructions

### 1. Establish the baseline

Confirm the intended checkout, branch, working tree and push remote. Follow [two-host handoff](../docs/development.md). Read [AGENTS](../AGENTS.md), [status](../docs/status.md), the latest [progress](../docs/progress.md), [decisions](../docs/decisions.md), [architecture](../docs/architecture.md), [roadmap](../docs/roadmap.md), [tracker](../specs/README.md) and relevant specs. Run `make check`. Report any pre-existing failures. Resume from current evidence without reopening completed tasks.

### 2. Establish contracts and divide ownership

Astra owns shared schemas, migrations, CLI, browser, rendering integration, benchmark 024, creative judgments, QA, tracking and Git. Start with the smallest versioned synthetic records needed for the first joined draft and failing contract tests. Reuse the working catalog, analysis and renderer. Keep existing plan reads and approvals intact.

Start independent work immediately after the contract boundary is clear. Use the tracker if any of these initial slices are already done.

- **A · Music — 027 → 028.** Analyze a whole song, group repeated phrases, audition them and honor owner locks. Test a quieter owner-selected hook against a louder alternative.
- **B · Creative — 025 → 026 → 029 → 030.** Start with resumable reference intake, then retrieve timecoded techniques and generate original briefs. Use synthetic batches until the owner's examples are available.
- **C · Visual — 033 and 031 → 032, 034–036.** Prove original typography without footage, research visuals using offline fixtures and build synchronized cinematic scenes. Respect the specific dependencies in the tracker.

Where available, give two helpers independent public test or module tasks while Astra handles the third track and reviews the benchmark. Assign explicit non-overlapping files, synthetic inputs, failure cases and a stopping point. Keep only one heavy inference or encode active. If delegation is unavailable, interleave small local slices and parallelize independent lightweight checks. Never pretend a helper ran.

### 3. Enforce model and cost boundaries

Use GPT-6.3 Astra as lead. For optional implementation, tests and review, inspect T3 orchestrator_capabilities before the first delegate_task. Require providerInstanceId "opencode", model "opencode-go/muse-spark-1.3-contributor" and target.options.variant "high" by default or "xhigh" for difficult tasks. Confirm supported settings, included usage, disabled paid fallback and isolation before dispatch. A model listing alone cannot establish billing or isolation. If any check fails, skip that delegation, document why and continue locally. No substitute provider, paid endpoint or account changes.

Use explicit isolated public-only briefs. Never share private chat, secrets, original media, lyrics, production records or live provider data with Contributor. Helpers do not stage, commit, push or publish. Astra inspects and integrates their results. Log requested and confirmed model, effort, work and limitations separately.

### 4. Prove quality before expansion

Use the repository skills and design rubric. Prioritize one or two compelling hooks, or the owner's explicit choice. Never divide a song evenly or impose a reel quota. Produce genuinely different treatments around the same audio. First demonstrate a type-led reel and a cinematic reel on one locked hook. Verify identical source samples and inspect actual playback. Keep provider, rights, listening and phone limitations explicit.

Continue through eligible integration specs 037–042 and the matched Sirhaana comparisons. Preserve original artifacts and work privately. Keep the unseen song out of development and tuning. Run 043 only when its prerequisites and an authorized held-out song are available. Do not request a new song to unblock engineering. Never post, publish media or alter releases.

### 5. Ship small increments

For each coherent change, run focused success and failure tests and make check. Run make browser-check for changed browser behavior. Inspect the relevant outputs and record which host ran each check. Update specs/README.md, docs/status.md and append dated evidence to docs/progress.md, including blockers, delegation and the exact next action. Record changed product decisions in docs/decisions.md.

Review staged public files, commit and push each independently verified increment to origin/main and confirm the remote SHA. Share commit links. Preserve intervening changes and never force-push. Continue any safe independent work when one track is blocked. At handoff report each track's verified result, remaining creative and device checks, next eligible IDs, remote commit links and Mac sync instructions.
