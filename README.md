# Real Studio

**[Run the Astra sprint](prompts/continue.md) · [Track the engines](specs/README.md) · [Current capabilities](docs/status.md) · [Fedora and Mac handoff](docs/development.md)**

Real Studio is a local music reel studio for Fedora and macOS. The V2 goal is to turn one song into a collection of distinct reels built around its strongest hook. The owner can name a phrase or let the studio recommend one. Sirhaana V1 is the creative baseline.

[Ishq Ho Raha · 20 reels](#ishq-ho-raha--ehsaas-music) · [Sirhaana · 6 reels](#sirhaana--ehsaas-music)

## Available now

[Browser review](docs/private-access.md) supports private uploads, song auditions, manual trimming, optional lyric timing suggestions and song-only V2 previews with authored sample text. Add a video for manual editing. The [CLI](docs/cli.md) supports multi-shot plans, approved full-resolution exports and silent companions. Private media stays outside Git.

## In development

| Engine | Planned responsibility | Specification |
| --- | --- | --- |
| Music Intelligence | Find one or two hooks, preview alternatives and preserve owner choices | [Song map](specs/027-song-map.md) · [Hooks](specs/028-hook-selection-and-locks.md) |
| Creative Intelligence | Study inspiration, remember preferences and direct distinct interpretations | [Inspiration](specs/025-bulk-inspiration-intake.md) · [Direction](specs/030-creative-director.md) |
| Visual Production | Source footage, design typography and compose cinematic or type-only scenes | [Research](specs/031-visual-research.md) · [Typography](specs/033-typography-as-picture.md) |

The [roadmap](docs/roadmap.md) connects these engines to [review](specs/037-creative-critic.md) and [delivery](specs/042-private-delivery.md). The offline prototype can pair type with approved tagged footage. Full autonomous production remains in development. See the [decision log](docs/decisions.md) and [verified progress](docs/progress.md).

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
make check
.venv/bin/real-studio serve --port 0
```

Media commands prefer explicit preflight paths, then repository-local `.tools/bin`, then PATH. Supply FFmpeg and FFprobe with libass, libx264 and AAC. Preflight downloads nothing.

Open the URL printed by the server and sign in with its temporary code. To create optional planning sheets, run the following in a separate terminal from the checkout.

```sh
.venv/bin/real-studio start song-01 --reel midnight
.venv/bin/real-studio start song-01 --reel performance
```

Both commands share one [song brief](src/real_studio/templates/song.md) and create separate [edit sheets](src/real_studio/templates/edit.md). Repeat a command to find existing files without changing them. Use short lowercase IDs. The default folder is `~/Videos/Real Studio/productions/song-01`. To change it, set `REAL_STUDIO_HOME` to an absolute private directory outside Git. Planning needs no media tools, provider keys or model connection.

## Find the right page

- [Media command guide](docs/cli.md)
- [Production workflow](docs/workflow.md) and [requests to use in chat](prompts/production.md)
- [Design system](docs/design-system.md) and [style defaults](configs/styles.toml)
- [Current status](docs/status.md), [roadmap](docs/roadmap.md) and [next specifications](specs/README.md)
- [Architecture and storage](docs/architecture.md) and [Codex instructions](AGENTS.md)

## Ishq Ho Raha · EHSAAS MUSIC

[Browse all 20 reels](https://github.com/Harsh16gupta/real-studio/tree/ishq-ho-raha-001) · [Download the campaign ZIP](https://github.com/Harsh16gupta/real-studio/archive/refs/heads/ishq-ho-raha-001.zip)

Start with [Ek phool](https://raw.githubusercontent.com/Harsh16gupta/real-studio/ishq-ho-raha-001/Live-01.mp4) for the flower behind her ear, [Ek din](https://raw.githubusercontent.com/Harsh16gupta/real-studio/ishq-ho-raha-001/Live-09.mp4) for the café scene and goodbye, or [Khidki](https://raw.githubusercontent.com/Harsh16gupta/real-studio/ishq-ho-raha-001/Live-02.mp4) for the transition from the train to the mountains.

The [live-action contact sheet](https://raw.githubusercontent.com/Harsh16gupta/real-studio/ishq-ho-raha-001/Live-Contact.jpg) and [illustrated contact sheet](https://raw.githubusercontent.com/Harsh16gupta/real-studio/ishq-ho-raha-001/Illustrated-Contact.jpg) show the two sets. After extracting the ZIP, open **Live.html** or **Illustrated.html** to play each collection offline. The archive includes silent versions, covers, earlier cuts, captions, source notes and production scripts.

These 540 × 960 review edits run at 30 fps. Music and footage rights remain with their respective owners. The collection grants no permission to reuse third-party material.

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
