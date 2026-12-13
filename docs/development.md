# Fedora and macOS handoff

One Astra session integrates into [main](https://github.com/Harsh16gupta/real-studio). Both machines can run the studio independently. GitHub transfers committed source, documentation and tests. Private uploads, databases, credentials, models, render caches and outputs stay on the machine that created them. The laptops can use different networks.

## Start or switch machines

Use the existing checkout. On Fedora use `cd "$HOME/Projects/Real Studio"`. On the Mac use `cd ~/Projects/real-studio`. Verify the repository if an old empty checkout is open. Check [setup prerequisites](../README.md#start-locally) on each host.

```sh
git status --short --branch
git remote get-url --push origin
git fetch origin main
git log --oneline --left-right HEAD...origin/main
```

Expect the Harsh16gupta/real-studio repository and a clean main branch. If there are local edits or unique commits, inspect and preserve them before integrating. Avoid resetting or overwriting the other machine's work. For a clean main with no unique local commits, update with the following commands.

```sh
git pull --ff-only origin main
git rev-parse HEAD
make check
```

On macOS set `export PATH="$(brew --prefix ffmpeg-full)/bin:$PATH"` before the checks in a fresh shell. Compare HEAD with the lead's verified commit or a later main containing it. Stop any existing local studio with Control+C in its terminal and restart with `.venv/bin/real-studio serve --port 0`. Use the newly printed URL and keep the login code private. See [owner review](private-access.md).

## Deliver a checkpoint

- One focused behavior with its tests, evidence and docs per commit. Keep each intermediate main usable. Avoid unrelated formatting changes.
- Inspect real outputs and run the [sprint checks](../prompts/continue.md). For docs-only changes run `make check` before each push, including the tracker tests. Also check local anchors and examples. Keep the tracker authoritative. Record platform gaps.
- Fetch again, compare HEAD with origin/main and inspect the push URL. If main advanced, integrate safely, review and repeat affected tests before pushing. Coordinate a single writer across machines.
- Stage only reviewed public paths. Inspect `git diff --cached --stat`, `git diff --cached` and `git diff --cached --check`. Exclude generated outputs, private paths and sensitive logs. Commit, then run `git push origin HEAD:main`.
- Compare `git rev-parse HEAD` with `git ls-remote origin refs/heads/main`. If another commit landed, fetch and verify ancestry. Report the verified commit URL or exact push blocker. Never force-push. Hand off via the latest [progress entry](progress.md).

Use an independent private backup for irreplaceable sources. A Git pull cannot restore a studio library. No cloud media sync is implied.
