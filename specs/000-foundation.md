# 000 · Production planning foundation

**Objective and scope** — Create a reusable song brief and an independent sheet per reel. Keep production data private while publishing tooling and creative guidance.

**Dependencies** — Linux, Make and uv.

**Input and output** — Song ID, optional reel ID and workspace override produce Markdown sheets under the private production folder.

**Behavior** — Initialize only missing files. Each reel links to its shared song. Separate source intake, typography decisions and sign-off.

**Acceptance** — The installed entry point starts a song without provider keys. Repeat runs preserve edits. Independent cuts share one brief. The checkout remains free of private files.

**Tests** — Run the [CLI tests](../tests/test_start.py) and [foundation checks](../tests/test_foundation.py). Install the wheel in an empty environment and inspect the generated links.
