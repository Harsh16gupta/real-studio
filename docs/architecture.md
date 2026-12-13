# System boundaries

**Today** — The CLI generates private Markdown sheets and supports the [local rendering workflow](cli.md). Accessible chat attachments can be copied into the private workspace by an operator. Skills guide decisions during a Codex session. The sheets hold editorial notes. They are not executable render instructions.

## Target data flow

1. A CLI or authenticated private browser client submits media and a brief to the selected host’s private workspace. Preserve the original file, hash and provenance. The [single-owner browser](private-access.md) supports resumable uploads, draft playback and single-shot revisions through opaque IDs. Keep server access private, with authenticated transport, file limits and an explicit user boundary.
2. FFprobe inspects streams. Local analysis caches proxies, scenes, music sections and lyric cues once per asset version. SQLite records asset IDs, reference-only status, source, terms, attribution, edits and usage. Keep editorial corrections distinct from model proposals.
3. A director (human or Codex) selects a moment, visual premise and shots. Save a versioned JSON plan validated with Pydantic. The plan captures asset hashes, millisecond ranges, rational frame rate, crops, typography, grade, overrides, output profile and parent revision. Use half-open ranges and derive frame boundaries from absolute time to avoid cumulative rounding.
4. FFmpeg builds the picture and audio. Simple lyrics use ASS/libass. Evaluate Remotion for independently cached transparent graphics when masks or complex animation justify it. Fonts, tool versions and animation seeds belong in the render manifest. No network or model calls during render.
5. Review a proxy, then encode the master once. Remux the silent version without re-encoding. Default to 1080 × 1920, 30 fps, H.264, yuv420p, AAC 48 kHz and fast start. Validate declared color against actual source conversion. Attach QA, credits and the chosen music in-point.

## Cost, recovery and parallel work

Prefer local hashing, probing, scene detection, audio features and rendering. The optional CPU INT8 transcription path produced imperfect word and timing suggestions in a local trial. Keep its output separate from corrected text. A corrected lyric file is authoritative for spelling. Use Codex for intent, shot choices and critique. An external model is optional and needs a verified ID, credential scope and cost limit. Never infer billing or unattended API access from a subscription.

Plan one bounded local worker for heavy transcription or full-size encoding on the 4-core, 15 GiB reference machine. Allow lightweight independent work per input or per variant. Keep shared song data read-only during parallel edits. Give each job a distinct scratch directory. Cache stage results by input hashes, relevant settings, code/tool versions and upstream results. Validate a temporary result before atomic promotion. On failure record the stage, keep prior outputs and retry the affected branch. Add a queue only when there is persistent demand.

## Private data and recovery

Use `REAL_STUDIO_HOME` (default `~/Videos/Real Studio`) outside the public repository.

| Location | Contents | Recovery |
| --- | --- | --- |
| inbox/ | New transfers | Verify size and SHA-256 against the original before cleanup |
| library/ | Songs, footage, references, fonts and evidence of rights | Preserve originals and source records |
| productions/ | Song briefs, per-reel sheets, plans, corrections, reviews and masters | Version locally and copy approved revisions |
| database/ | SQLite catalog | Take consistent SQLite backups and test restoration |
| cache/ and models/ | Proxies, derived data and downloadable weights | Rebuild from recorded versions |

Maintain an independent encrypted backup of irreplaceable material on separate storage when available. Verify hashes and restore a sample production before deleting any source. Public Git history and release assets cannot restore a private production.

## Provider boundaries

Use [Pinterest](pinterest.md) for reference links or transient authorized reads. Keep API data out of the local catalog. When keys are available, use [Pexels](https://www.pexels.com/api/) and [Pixabay](https://pixabay.com/api/docs/) for targeted footage requests. Recheck current terms and attribution rules at implementation. Cache provider responses as permitted, avoid bulk harvesting and keep credentials outside Git. Stock search results and film references are candidates. Check use rights before marking a clip production-ready. Retain evidence for the composition, recording, footage and promotion independently.

## Optional model assistance for development

The production engine must run with no remote model. For development, an orchestrator can assign one bounded, independently testable task per helper. Good trial tasks are writing a test from a public spec, drafting an empty-state component against synthetic data, or reviewing accessibility labels. Give each task explicit inputs, deliverables, file scope and a stopping condition. Keep the integration review, tests, commits and releases with the lead.

One candidate is [Muse Spark](https://dev.meta.ai/docs/muse-spark) through [OpenCode Go](https://opencode.ai/docs/console/go/), model ID `opencode-go/muse-spark-1.3-contributor`. This is an optional development tool, separate from the application runtime. Contributor prompts and completions may be used for training. Use only public or synthetic context in an isolated workspace with no private media, logs, secrets or inherited private chat. If isolation, authorization or included usage cannot be confirmed, skip the helper. Avoid paid fallback. Check the actual account limits before any trial.

Compare a small pilot against the same acceptance tests run locally. Record task success, fixes required, time and metered usage. Continue only when quality holds and review overhead is worthwhile.

## V2 engine contracts

Planned interfaces for [the three tracks](roadmap.md). Establish minimal strict schemas and synthetic examples before concurrent edits. Reuse v1 IDs and validators where compatible. Keep these artifacts in the private workspace.

| Producer → consumer | Record | Minimum content |
| --- | --- | --- |
| Music → director | Song map | Master ID and digest, sample rate, duration, cue origins, section ranges, occurrence groups, confidence |
| Music → collection planner | Hook selection | Map revision, hook and occurrence IDs, source sample bounds, priority, alternatives, mode, locks and uncertainty |
| Inspiration → director | Reference observation | Reference-only ID, interval, observed craft, inferred meaning, adaptation, confidence and feedback scope |
| Director → production | Creative brief | Hook revision, premise, opening, turn, ending, shot needs, type intent, fallback and variation ID |
| Production → renderer | Scene plan | Hook and brief revisions, verified source IDs or canvas, ranges, layers, cues, font hashes, grade, seeds and output profile |
| Critic → revision and delivery | Review record | Artifact digest, parent revision, findings by time, available modalities, locks, proposed patch and separate approval states |

Each record carries a schema version, input revisions, configuration or tool versions and immutable ID. Reject unknown versions and stale inputs. Use half-open intervals. Source samples are authoritative for audio locks. Derive master milliseconds and relative frames from absolute boundaries with documented rounding. Changing the master invalidates timing. A new font must leave the hook and picture intact. Never turn a reference ID into a production source through hash equality.

Astra coordinates creative planning, approval boundaries and integration. Music analysis and hook selection form track A. Reference interpretation, preference memory and direction form B. Research, shot selection, typography, compositing and color form C. Critique, technical QA and revision operate across tracks. These responsibilities can share processes. Keep optional connected reasoning outside the offline renderer. Report when only deterministic analysis is available. No embedded account credentials or assumed paid inference.

Before integration, test a synthetic record through each consumer, a deliberately invalid record, a stale revision, a repeated hook with distinct variation IDs and a type-only scene. Do not log private payloads in CI or send them to development helpers.
