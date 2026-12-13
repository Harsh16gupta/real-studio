# Real Studio

**[Track every specification](specs/README.md) · [Copy the Astra prompt](prompts/continue.md) · [Development log](docs/progress.md) · [Check current status](docs/status.md)**

Plan music reels on a private Fedora machine. Keep the song, artist footage and edit decisions there. This public repository holds the tooling, creative workflow and a previously released collection.

**Today** you can attach a song, optional lyrics and clips in a connected chat. Say which clips can appear in an edit and which are references. A person or Codex working on the machine can fill in the production sheets and prepare edits. The [local CLI](docs/cli.md) can index approved media, preview vertical crops, validate timed JSON edits, propose lyrics with an optional local CPU model and render private Midnight drafts and paired masters.

[Private browser review](docs/private-access.md) supports authenticated resumable uploads, auditions and single-shot preview revisions. Real remote-device review is pending.

## Pinterest references

[Save Pin and board links offline or view an authorized board](docs/pinterest.md). No API key is required for personal bookmarks. Live reads have been tested with simulated responses only.

## Start locally

The media tests use Noto Serif. Install other families as needed for your own edits. On macOS with Homebrew and Make, prepare the terminal with these commands. Repeat the PATH export in each new shell.

```sh
brew install uv ffmpeg-full fontconfig
brew install --cask font-noto-serif
export PATH="$(brew --prefix ffmpeg-full)/bin:$PATH"
```

With uv and Make installed, run these from the checkout. Setup installs Python 3.12 and locked dependencies inside the checkout. The first setup needs internet access.

```sh
make setup
.venv/bin/real-studio preflight --profile preview
.venv/bin/real-studio start song-01 --reel midnight
.venv/bin/real-studio start song-01 --reel performance
make check
```

Media commands prefer explicit preflight paths, then repository-local `.tools/bin`, then PATH. Supply FFmpeg and FFprobe with libass, libx264 and AAC. Preflight downloads nothing.

Both commands share one [song brief](src/real_studio/templates/song.md) and create separate [edit sheets](src/real_studio/templates/edit.md). Repeat a command to find existing files without changing them. Use short lowercase IDs. The default folder is `~/Videos/Real Studio/productions/song-01`. To change it, set `REAL_STUDIO_HOME` to an absolute private directory outside Git. Planning needs no media tools, provider keys or model connection.

## Find the right page

- [Media command guide](docs/cli.md)

- [Production workflow](docs/workflow.md) and [requests to use in chat](prompts/production.md)
- [Design system](docs/design-system.md) and [style defaults](configs/styles.toml)
- [Current status](docs/status.md), [roadmap](docs/roadmap.md) and [next specifications](specs/README.md)
- [Architecture and storage](docs/architecture.md) and [Codex instructions](AGENTS.md)

## Sirhaana · EHSAAS MUSIC

[Open the six-reel collection](https://github.com/Harsh16gupta/real-studio/releases/tag/sirhaana-001)

[Watch all six in one preview](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/Watch-all-six.mp4) · [Download all six with music](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/Sirhaana-Six-Reels.zip) · [Download silent versions](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/Sirhaana-Silent.zip)

| Full-resolution MP4 | Length | Treatment |
| --- | ---: | --- |
| [Tum Jo Mile](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/01-Tum-Jo-Mile.mp4) | 18.4 s | Sunset silhouettes |
| [Shaam Subah](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/02-Shaam-Subah.mp4) | 18.3 s | Evening and morning in split screen |
| [Sirhaana](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/03-Sirhaana.mp4) | 18.3 s | Rain and word-by-word lyrics |
| [Bas Hum Dono](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/04-Bas-Hum-Dono.mp4) | 13.9 s | Train window to mountains |
| [Duaa](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/05-Duaa.mp4) | 18.4 s | Golden Devanagari and Roman Hindi |
| [Thikaana](https://github.com/Harsh16gupta/real-studio/releases/download/sirhaana-001/06-Thikaana.mp4) | 23.1 s | A portrait of home |

The full edits are 1080 × 1920 at 30 fps. Both ZIPs include approximate lyric timings and footage sources. Use the release assets for the videos. Cloning the repository does not fetch release assets.

The music and reference footage belong to their respective rights holders. This collection does not grant permission to reuse third-party material.
