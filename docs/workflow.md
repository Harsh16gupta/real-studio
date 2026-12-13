# One song, many edits

Start with the song. Ask for no footage by default. A connected operator can direct the work today. The [V2 engines](roadmap.md) will automate these decisions. The browser can generate typography from audio alone. The manual editor still needs a clip.

## Choose the hook before the visuals

Honor a specified range or phrase. For a repeated line, audition the occurrences before locking one. Otherwise listen through the master and recommend the strongest one or two self-contained moments with reasons. Mark uncertain choices. Do not spread edits evenly across the song.

Plan several ideas around the primary hook. Allocate a secondary only when it has a purpose. Record the source, boundaries and intended number of treatments per hook. Compare a typography-led idea with a cinematic one. Reject differences limited to color or font swaps. Preserve approved music during visual revisions.

## Once per song

Run `real-studio start <song-id>` in the activated environment. Work in the private [song sheet](../src/real_studio/templates/song.md).

| Stage | Decision and artifact | Safe parallel work |
| --- | --- | --- |
| S1 · Inventory | Record master version, artist, language, available rights and separate source clips from inspiration. Preserve originals. | Hash files and gather source notes. |
| S2 · Listen | Mark vocal entries, rests, transitions, emotional turn and possible ends in master time. Compare artist text with the recording. | Inspect footage while lyrics are checked. |
| S3 · Direction | Pick a recurring image, audience, one visual rule and a cliché to avoid. Shortlist excerpts with reasons. Respect a fixed duration or offer alternatives. | Explore different stories against the same cue map. |
| S4 · Set review | After the cuts exist, remove redundant treatments while retaining intentional hook repeats, choose the strongest versions and note what to carry into the next song. | Prepare credits, covers and handoff notes. |

For an artist campaign, confirm the recording version, credits, release date and agreed wording. An editorial fan post and an official announcement can use the same production stages. Label them accurately.

## For each reel

Run `real-studio start <song-id> --reel <reel-id>`. A new [edit sheet](../src/real_studio/templates/edit.md) points to the same brief. The start command only creates files. A person or Codex completes the stages below.

1. **R1 · Story.** Write the opening image, the change prompted by a word or sound, and the final image. Give each variation a different premise.
2. **R2 · Shots.** List specific actions, subject, light and camera direction. Review small previews. Check the vertical crop before obtaining high-resolution selects. Keep the simplest cut that communicates the idea.
3. **R3 · Typography.** Follow [T1–T4](design-system.md). R2 and type sketches can overlap. Confirm placement on the selected moving shots before approval.
4. **R4 · Assemble.** Make a 540 × 960 draft. Compare the picture edit alone and with sound and type. Keep the same audio when comparing treatments.
5. **R5 · Critique.** Review at phone size, record one concrete issue with a timestamp, revise and recheck. Show the strongest drafts. Repeat as needed.
6. **R6 · Deliver.** Verify the full-resolution master and silent companion. Record source offset, creative approval, credits and unresolved permission questions. Keep exports private until an authorized release.

## Revise without losing decisions

Use a new revision with the parent ID, changed fields, locked decisions and review result. Only mark downstream checks stale where the change matters. Today these are editorial instructions. The planned engine will apply the dependencies automatically.

| Change | Retain | Revisit |
| --- | --- | --- |
| Font or line break | Audio, words, selected shots | T2–T4, composite and review |
| Replace a shot | Song cues, other shots, design intent | New crop, neighboring cuts, grade, placement and review |
| New master recording | Brief and reference notes | Timing, alignment and every dependent edit |
| Silent copy | Verified picture | Remove audio, verify picture parity and note offset |

If footage or terms are uncertain, keep the edit in draft and identify what would resolve it. A muted or very short extract still needs its own source record.
