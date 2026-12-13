# Local media commands

Run from the checkout after `make setup` and `source .venv/bin/activate`. Choose a private absolute `REAL_STUDIO_HOME` outside Git. Use a trusted local tool build. Keep all plans, source information and exports private.

```sh
real-studio preflight --json
real-studio intake /path/to/music.wav music session --evidence "permission record" --approved
real-studio intake /path/to/shot.mp4 footage camera --copy --attribution "creator"
real-studio intake /path/to/example.mp4 reference inspiration
```

Use the returned source ID, never the hash, in edit decisions. Default intake indexes in place. Only specify `--approved` with evidence covering the intended use. Reimporting with different evidence creates another ID. A reference ID can never be approved. Use self-contained media files with a known duration. FFmpeg checks decoding at intake.
