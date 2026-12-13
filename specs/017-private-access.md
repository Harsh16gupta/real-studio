# 017 · Private studio and remote intake

**Objective and scope** — Give the owner a private way to send source files from a PC or phone to Fedora. Keep the public repository independent of the web app.

**Dependencies** — Specifications 002.

**Input and output** — An authenticated session and resumable file transfer produce a private upload receipt and verified intake ID.

**Behavior** — Bind locally by default. Document private authenticated transport for remote use. Stage bounded chunks with server-generated IDs. Inspect format, size, free space and checksum before import. Reject path traversal and clean up abandoned transfers.

**Acceptance** — A reconnect resumes a partial file without duplicates. Unauthorized sessions cannot upload or retrieve data. No API secrets reach the client. Private uploads never enter Git or a public web directory.

**Tests** — Test a dropped connection, duplicate chunk, bad hash, invalid type, disk quota and logged-out requests. Verify on a real remote device before marking remote access complete.
