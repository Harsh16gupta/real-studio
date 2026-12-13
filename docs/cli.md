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
