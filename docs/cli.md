# Local media commands

Run from the checkout after `make setup` and `source .venv/bin/activate`. Choose a private absolute `REAL_STUDIO_HOME` outside Git. Use a trusted local tool build. Keep all plans, source information and exports private.

```sh
real-studio preflight --json
real-studio intake /path/to/music.wav music session --evidence "permission record" --approved
real-studio intake /path/to/shot.mp4 footage camera --copy --attribution "creator"
real-studio intake /path/to/example.mp4 reference inspiration
```

Use the returned source ID, never the hash, in edit decisions. Default intake indexes in place. Only specify `--approved` with evidence covering the intended use. Reimporting with different evidence creates another ID. A reference ID can never be approved. Use self-contained media files with a known duration. FFmpeg checks decoding at intake.

## Select a shot

`real-studio select ID 0 4000 --x 0.86` inspects four seconds starting at zero, anchored near the right edge. Use normalized subject coordinates `--x` and `--y`, or `--wide` for a padded fit. Inspect the returned private PNG. Scale above 1 requires enlargement. Border warnings can also indicate a dark scene. Times throughout are integer milliseconds with an exclusive end.

## Validate an edit

Save a private JSON file using IDs from approved imports. Use `real-studio validate /absolute/path/edit.json`. The returned revision identifies the exact resolved plan. Change a copy of the input and add `"parent"` with the previous revision ID to carry locks forward.

```json
{
  "version": 1, "music": "music-id", "offset": 500, "fps": "30/1",
  "shots": [{"asset": "footage-id", "start": 0, "end": 4000, "source": 200, "x": 0.5}],
  "lines": [{"start": 300, "end": 2600, "text": "A passing light"}],
  "style": {"font": "Noto Serif", "grade": "midnight", "y": 0.4},
  "locks": ["music", "offset"]
}
```

Shot and line times are relative to the edit. `source` and `offset` are measured from the original video and music respectively. Use a line's optional `font` for a separate script. Choose a family installed through fontconfig that covers the entire line. Use separate timed lines for different families. The baseline accepts square pixels and a portrait profile. See [the schema](../src/real_studio/plan.py) for defaults and allowed fields.

## Render

Run `real-studio render REVISION` for a 540 × 960 preview. After review, use `real-studio render REVISION --final` to create a 1080 × 1920 music master and matching silent remux. Each run gets a new directory below `productions/renders`. The QA record includes stream checks, tool versions, original offset and picture hashes. Use SDR footage only. Review type clearance, sound, color and looping before delivery. A successful render never implies release approval.

## Library

`real-studio scan ID --tags "quiet mountain" --x 0.6` indexes a video of up to ten minutes. Review the 10 fps detection and set all internal boundaries with `--cuts 1500,4200` or `--cuts ""` to merge every cut. Manual boundaries survive rescans. `real-studio search "quiet mountain" --unused` filters approved footage by exact tag words and past master use. Use `--references` separately. Compare preview paths before choosing from a similarity group.

## Optional footage candidates

`real-studio stock pixabay "moving train" "night window" --orientation portrait --seconds 4` requests one page and returns at most five matches. Use `pexels` or `pixabay` with a privately configured `PEXELS_API_KEY` or `PIXABAY_API_KEY`. Review the creator, source page, license and actual use. Acquire a selected original manually. Repeat the command with `--pick PROVIDER_ID --file /absolute/local.mp4` for unapproved intake. Keep separate evidence for any later approval. No key is needed for plain intake.

Checked [Pexels video endpoints and attribution](https://www.pexels.com/api/documentation/?language=javascript), [key availability](https://help.pexels.com/hc/en-us/articles/900004904026-How-do-I-get-an-API-key) and [Pixabay API rules](https://pixabay.com/api/docs/). Make individual searches only. Private normalized results are reused for 24 hours. Refresh on expiry. No automatic retry or redirect. Live access remains untested.

## Music

`real-studio moments MUSIC_ID --duration 18300` ranks up to three windows, writing private PCM auditions and a cached 50 ms energy and onset map. Omit duration for an automatic window up to 18 seconds. Supply `--start` and/or `--end` to lock master milliseconds. Keep the returned source sample offsets. A peak is a possible musical change and the beat marks are energy attacks. Review the words, release and loop by ear, especially for low-confidence matches. Inputs up to 30 minutes.

## Timed text

`real-studio cues MUSIC_ID words.lrc --language hi-Latn` writes an immutable cue set. SRT supports explicit rests. For LRC insert an empty timestamp at a rest. Use `--shift -100` for imported markings 100 ms late and `--artist-text spelling.txt` for one supplied spelling per line. Manual JSON is a list of `start`, `end`, `text` objects in master milliseconds with optional `roman`, `uncertain`, nested `words` and `syllables`.

Use `real-studio cues MUSIC_ID patch.json --parent CUE_REVISION` with a patch such as `{"0":{"text":"A passing light","uncertain":false}}`. Indices start at zero. Resolve flagged lines by ear. Subtract the plan's offset before copying master ranges to the edit.

## Type proof

Use `real-studio typeproof REVISION 700` inside an active line. Inspect both PNGs, the clean preview and transparent FFV1 layers. The MKVs use premultiplied alpha. The default safe area is advisory and cannot detect faces. For the selected treatment set `style.motion` to `highlight` or `reveal` on a new child plan and render again. Use explicit line breaks, an installed family covering each line and compare at native fps before approval.

## Picture

Add an outgoing shot's `"picture":{"end_x":0.7,"exposure":0.03,"transition":"wipeleft","handle":400,"note":"Follow the passing window edge"}`. A wipe extends the outgoing picture into the next shot. Check `picture.json` for cut fallback and transfer assumptions. Match cuts are director-aligned hard cuts. Exposure is an additive brightness correction before the grade. Use SDR and inspect faces manually. Run `real-studio loop REVISION RUN_ID` with the last directory name from a preview.

## Concepts

Choose an approved direction and music window in the song sheet, then validate the timed plan. `real-studio treatments REVISION "opening window" "train passing" 2100` searches scene tags and proposes a hold and a cut at 2100 ms. Pass `--technique` for the reference observation or `--hero` and `--reply` for manual source IDs starting at zero. The pair shares an opening intentionally. A fresh reply ranks above a hold, a reused reply below it. Review continuity before rendering. Style inherits unless explicitly replaced with `--style` and a configured name. Check installed fonts first.

## Resume jobs

`real-studio batch REVISION_A REVISION_B --request preview` serializes batch work under the workspace lock. Use `prepare` for analysis and decision records or `final` for the music and silent pair. Repeat to recheck and reuse verified stages. Inspect `productions/jobs` for status. The child memory metric is the process-wide high-water mark. Type changes reuse verified FFV1 picture frames and song analysis. Allow extra space for lossless tracks under `cache/picture`. Avoid concurrent direct render calls during batch work.

## Review package

`real-studio package REVISION PREVIEW_RUN_ID MASTER_RUN_ID /private/review.md` decodes and verifies both runs, extracts three covers, joins the loop and writes a private ZIP with checksums. Include only notes intended for this private archive. Inspect the report for missing attribution, unresolved permission, clipping, rendered type outside the safe area and still or dark spans. The draft caption is generic. The archive records pending creative and phone approval and makes no publication request.

See [private transfer setup](private-access.md) for local authenticated intake.

## Campaign rehearsal

`real-studio campaign /private/choices.json` reads a JSON array of preferred revisions. Each row needs a unique `song` ID, `title`, ISO `release` date, validated `revision`, `hook`, SHA-256 `cover_hash` and integer `priority` from 0 to 100. Optional `skip` preserves the item outside review. Set `cleared` and the exact `approved_revision` only after review. Provide `repeat_reason` for a deliberate visual or hook repeat. A separate `agreement` reference and `artist_copy` are required for official wording. Keep `editorial` independent and verify it manually. Neither review queue grants permission to post.

For a foreground wipe, set an outgoing shot's `picture.transition` to `mask`, `picture.handle` to the overlap in milliseconds and `picture.matte` to a separately approved 9:16 footage ID. White reveals the incoming shot. The matte starts at zero. Review source transfer notes before grading. Fully tagged supported SDR inputs are converted to BT.709. Supply normalized SDR originals when tags are incomplete.

## Optional local speech proposals

Use `uv sync --locked --extra speech` with the checkout Python, then put a compatible [faster-whisper](https://github.com/SYSTRAN/faster-whisper) model in `REAL_STUDIO_HOME/models/faster-whisper-tiny` outside Git. The tested [multilingual Tiny checkpoint](https://huggingface.co/Systran/faster-whisper-tiny/tree/d90ca5fe260221311c53c58e660288d3deb8d356) uses model.bin, config.json, tokenizer.json and vocabulary.txt. Neither setup nor inference downloads weights automatically. Provide a different private model directory name with `--model`.

`real-studio transcribe MUSIC_ID --start 0 --end 12000 --language hi` proposes line and word timings in master milliseconds. The CPU uses INT8 and the workspace worker lock. Correct the returned revision with `cues --parent`. Existing lyric files stay separate. Review every word and split merged phrases. A model estimate never overrides an artist correction. The browser suggests up to 90 seconds at a time and only copies into an empty text field.

## V2 hook auditions

Run `real-studio hooks MUSIC_ID` for one acoustic recommendation. Inspect the private map for zero-based phrase indices and use `--occurrence 0` to pin one. Supply `--cue-revision HASH --quote "words"` for a corrected line, adding the occurrence index for repeats. For arbitrary exact boundaries pass both `--start` and `--end` in **source samples**, end exclusive. The WAV must decode to precisely this length. The acoustic fallback uses pause edges, relative energy and zero crossings. Continuous or weak material may need a manual choice.

## Offline V2 libraries

Use `real-studio inspire FOLDER` on a dedicated local tree of reference files. Rerun after interruption or add `--retry` for failed entries only. Originals are copied privately. `real-studio techniques --query opening` lists timecoded observations across all indexed reference scenes. Interpretations are tentative. For production use `real-studio research "drifting horizon" 7300` to check an approved, tagged, scanned take for 7300 ms. The shortlist uses motion, edge checks and manual tags. Verify action, faces and crop yourself. No remote search runs.

## Joined V2 drafts

Run `real-studio produce MUSIC_ID` with an indexed song. The local planner supplies authored demonstration copy and uses an estimated attack. Use `--copy 'Stay|a little|longer.'` for three custom lines or `--start 24000 --end 374400` for an exact sample lock. Default footage tags are `drifting horizon`. Override with `--query 'your tags'`. A suitable approved local take adds a cinematic preview. With no match the generated canvas stands alone. Both previews use the same WAV and the collection verifies compressed audio parity. These are private drafts only.

`real-studio taste PROJECT` inspects explicit reference feedback. Add `--observation HASH --decision favor` or use `dislike`, `forget` or `reset`. Use the same `--project PROJECT` in produce. A requested `--inspiration HASH` overrides stored feedback. The first adapter uses observed holds to choose between held and rising type. No semantic model runs.

## Review and scoped motion edits

Run `real-studio critique COLLECTION_ID --variation eclipse` or select `passage` to meter audio, check duration and inspect the loop numerically. Use the final directory name returned by produce. `real-studio revise COLLECTION_ID 'hold the last word'` creates a private child for the type draft. The other supported requests are `raise the last word` and `undo`. The default revision budget is one generation. An unchanged request preserves the original. Review both versions by ear and on a phone.

Use `produce MUSIC_ID --cue-revision HASH --quote "words"` to replace demonstration copy with timed text. Supply an occurrence index for repeated lines or use explicit sample bounds without a quote. Confirmed words must reconstruct the exact line, including punctuation, to animate separately. Uncertain words fall back to a whole line. Clipped units and timing uncertainty stay in the private manifest. Preview uses Noto Serif and refuses missing glyphs.

## Reviewed V2 delivery

Run `real-studio deliver COLLECTION_ID REVIEW.json` locally after review. The JSON object maps each selected variation (`eclipse` or `passage`) to its reviewer name in `reviewer`, the SHA-256 of that take's `manifest.json` in `manifest`, a proposed `caption` and four explicit boolean decisions for `creative`, `listening`, `phone` and `rights`. Only true decisions with approved catalog sources are eligible. Recheck music, text, fonts and footage rights before signing. These are operator assertions.

The verified private ZIP includes 1080 × 1920 music and silent MP4s, two PNG covers per variation, source sample offsets, credits, review data and checksums. Type is composed at export resolution. The generated backdrop uses the original 540 × 960 artwork scaled to fit. This command never posts or modifies source media.

## Behind-subject type

For a pretracked cinematic take, pass `produce MUSIC_ID --track TRACK.json`. Supply a version 1 JSON object with the source ID as `source`, source SHA-256 as `digest`, scene start in milliseconds as `start`, crop `anchor`, approved matte ID as `matte`, its SHA-256 as `matte_digest` and a numeric `confidence` from zero to one. Use the exact framing and start reported by research. Prepare a 30 fps portrait matte matching the whole hook, with white for the foreground. Below 0.8 confidence the renderer keeps text in front and records the fallback. The studio does not generate tracks automatically. Inspect obscured letters and edge drift.

For long stretches without pauses, the map also compares four seconds of energy and zero-crossing contours at strong onsets. Overlapping candidates end at quieter boundaries 6–24 seconds later. Similarity describes an acoustic entrance, not a verified chorus or vocal match. Explicit ranges and supplied cues retain priority.

## Local cinematic responses

With the default horizon search, `produce` also checks for an approved, distinct take tagged `night`. When available, the automatic edit cuts on a central attack, falling back to the midpoint without attack evidence. Otherwise it keeps the single take. Use `--layout hold`, `--layout cut` or `--layout split` to specify a treatment. Set `--response "tag words"` for a different second search. Both sources must cover the hook. Split framing crops the portrait views around the upper middle and places text in the band between them. Check actual subject framing. A foreground track requires a single hold.

## Automatic review

Every new collection includes technical reviews in `collection.json`. In automatic mode a large last-to-first image change on a cut can trigger one split-screen alternative. It must have identical encoded audio, pass the technical gates, reduce measured seam difference and leave fewer findings. A selected replacement keeps the earlier take in `original`. Explicit layouts stay locked. Use `--no-improve` to measure without revising. Frame similarity cannot determine whether a dramatic cut was creatively preferable.

Use `techniques --query "flash silent" --at 300` to filter by observed descriptors and a master timestamp in milliseconds. The 10 fps proxy flags one-frame excursions that return to the prior view, possible letterboxing, similar endpoints and absent audio streams. Manual cuts win. Rescan older references for these flags. `unindex REFERENCE_ID` removes scene retrieval entries without deleting original media, independently cleared footage or prior edit snapshots. Use `scan` to restore an entry.

## Hook-focused review order

Run `real-studio assemble REQUEST.json` on previously rendered takes. Supply version 2, an ordered `allocations` list with the hook revision in `hook` and a positive `count`, plus `reason` for any additional hook. Each entry in `candidates` names a `collection` directory ID and `variation` in preference order. Set `rejected` to true to exclude an edit. Give a `reuse_reason` for deliberate repeated hero footage.

The immutable order keeps source samples and artifact hashes, reports duplicate premises and unfilled counts, and can be regenerated from the same request. It selects existing takes only. It does not render new concepts to fill gaps.
