# Private transfer service

Run `real-studio serve` in a private terminal. One owner, one server per workspace. It listens on 127.0.0.1 port 8787. The local session code changes on restart. Keep it out of screenshots, logs and URLs. Restart to revoke all sessions. The HTTP-only cookie expires after eight hours. Do not run on a shared or untrusted host.

Keep the port off public interfaces. From a trusted client with existing SSH access, use `ssh -N -L 127.0.0.1:8787:127.0.0.1:8787 owner@private-host` after verifying the host key. Access the forwarded loopback address from that device. No direct LAN or internet deployment. No production remote-device claim. See [OpenSSH forwarding](https://man.openbsd.org/ssh.1), [OWASP upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) and [session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

Mutations require the matching loopback Origin and X-Studio header set to 1. POST the temporary code as the login body at `/login`. POST a JSON size, SHA-256 hex digest in `sha256`, role and optional evidence, attribution and approval to `/uploads`. Repeat the same request to recover the ID and byte offset. PUT chunks up to 1 MiB to `/uploads/ID?offset=N`, then POST to `/uploads/ID` to verify and import. GET that route for status. POST `/logout` to revoke the current session.

Files are limited to 512 MiB. Use trusted self-contained media. The server probes and decodes with local tools under your user account. Abandoned transfers are cleaned during subsequent upload starts after 24 hours. Completed copies remain in the private library. No filenames, server paths or provider credentials are required from the browser.
