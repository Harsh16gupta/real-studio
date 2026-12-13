# 006 · Pinterest references

**Objective and scope** — Save user-supplied links offline and optionally display board information with permission. Exclude publishing, scraping and footage acquisition.

**Dependencies** — Planning CLI. Only the live path requires an approved app and a read token.

**Input and output** — Song ID, pasted links and private notes produce reference-only records. A live request displays boards or Pins without a persistent result.

**Behavior** — Normalize known URL formats, strip tracking parameters and preserve existing notes. Keep the live path independent. Bound paging and avoid redirects. See [setup](../docs/pinterest.md).

**Acceptance** — Offline commands need no account. Live results, media, tokens and authorization headers do not enter the library or error messages. Check one authorized board against its actual contents before marking live access verified.

**Tests** — Run [offline and simulated API cases](../tests/test_pinterest.py) including invalid batches, hostile links, pagination and denied access. For live review record only success or failure and check that the workspace is unchanged.
