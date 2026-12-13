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
