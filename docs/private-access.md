# Private transfer service

Run `real-studio serve` in a private terminal. One owner, one server per workspace. It listens on 127.0.0.1 port 8787. The local session code changes on restart. Keep it out of screenshots, logs and URLs. Restart to revoke all sessions. The HTTP-only cookie expires after eight hours. Do not run on a shared or untrusted host.

If port 8787 is busy, check whether Real Studio is already running in another terminal. Use that terminal's code if so. Otherwise run `real-studio serve --port 0` to let the operating system pick an available port, or `real-studio serve --port 8788` for a specific port. Use the exact URL printed alongside the new code. A failed start never creates a usable session.

Keep the port off public interfaces. From a trusted client with existing SSH access, use `ssh -N -L 127.0.0.1:8787:127.0.0.1:8787 owner@private-host` after verifying the host key. Access the forwarded loopback address from that device. No direct LAN or internet deployment. No production remote-device claim. See [OpenSSH forwarding](https://man.openbsd.org/ssh.1), [OWASP upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) and [session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

Mutations require the matching loopback Origin and X-Studio header set to 1. POST the temporary code as the login body at `/login`. POST a JSON size, SHA-256 hex digest in `sha256`, role and optional display label, evidence, attribution and approval to `/uploads`. Repeat the same request to recover the ID and byte offset. PUT chunks up to 1 MiB to `/uploads/ID?offset=N`, then POST to `/uploads/ID` to verify and import. GET that route for status. POST `/logout` to revoke the current session.

Files are limited to 512 MiB. Use trusted self-contained media. The server probes and decodes with local tools under your user account. Abandoned transfers are cleaned during subsequent upload starts after 24 hours. Completed copies remain in the private library. The browser sends the file name without its extension as a private display label. The server uses generated IDs for storage. No device paths or provider credentials are required.

## Owner review

Open the printed URL (default `http://127.0.0.1:8787/`) in the browser on the host or the same forwarded port. Enter the terminal code. Choose **Add song**, then **Preview audio**. You can listen before adding video. Choose **Add video** to supply the picture for the reel. Each completed upload is selected automatically. Use the song and video menus to switch between saved files. If your studio was updated, previous browser uploads with a completed receipt appear automatically. Older files without a display name or credit have a number and duration.

Adding media to a private draft requires no credit or evidence fields. Songs and clips remain unapproved for full-resolution exports. Keep inspiration files under **References**. For a master, record permission and any required attribution through [CLI intake](cli.md) and use the resulting approved IDs in the production plan.

To resume an interrupted browser upload, select the same file with the same button. The browser hashes the complete file before chunking. Large files need enough device memory.

Use automatic selection, exact seconds or manual trim. The automatic duration is at most 18 seconds and fits the available song and video. Optionally enter lines in edit milliseconds, one per row, as `start | end | text`. The shot must cover the selected length. Render a private preview, adjust type or swap the shot, then save another draft. Compare at cue carries the playhead between overlapping drafts. The browser shows the newest revision for a track on selection. Reload after a conflicting edit in another tab. Use the CLI for multi-shot planning and delivery. Sign out on shared devices.

## Repeat the browser check

With local Chrome or Chromium, Noto Serif and the media prerequisites, run `make browser-check`. The first run needs network access for the isolated Playwright dependency. The journey uses a temporary synthetic workspace and an ephemeral loopback port. It checks keyboard login, song-only playback, video selection, timing errors, reference separation, two drafts, reload, matched comparison and logout at desktop and phone widths.

## V2 song-only preview

After **Add song**, choose **Generate from song**. The studio looks for a phrase and generates a typography preview with authored example text. A matching approved landscape in the scanned local library adds a cinematic take. With weak evidence, switch to **Manual trim** and lock a 1–60 second interval. Changing manual boundaries selects the lock automatically.

Use **Song-only drafts** to change takes at a shared time, or **Download draft** for a private MP4. Reload to recover completed takes. Use **Back to manual edit** for earlier manual revisions. Generation runs synchronously. Closing the tab does not cancel an encode. These previews have no master or publication approval.
