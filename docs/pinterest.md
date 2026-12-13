# Pinterest inspiration

**Start without a key.** Paste Pin or board links in a connected chat with a song ID and a short note about what to study. A connected operator can run the commands below. No need to put the references in a public issue or GitHub release. A saved link alone does not give the editor access to a private board or its footage.

## Offline

Run from the checkout after `make setup`. Replace the examples with your own links.

```sh
.venv/bin/real-studio pinterest add song-01 'https://www.pinterest.com/pin/123456789/' 'https://www.pinterest.com/creator/midnight/' --note 'Watch the light on the window'
.venv/bin/real-studio pinterest list song-01
```

These commands work without a network connection. The private directory `productions/<song>/inspiration/` holds user-supplied links and notes only, one JSON file per canonical link. Tracking parameters are dropped. A duplicate preserves the first note. Short pin.it links stay unresolved so an equivalent full URL can create a second entry. The tool does not extract titles, mirror images or copy video. Attach an accessible example separately for visual analysis.

## Optional authorized read

An [approved Pinterest app](https://developers.pinterest.com/docs/key-concepts/access-tiers/) and an [OAuth access token](https://developers.pinterest.com/docs/getting-started/connect-app/) are required. Use the minimum scopes in the [official v5 description](https://github.com/pinterest/api-description/blob/main/v5/openapi.yaml). Board listing uses `boards:read`. Listing Pins on a selected board also uses `pins:read`. Connected-account consent and token provisioning are separate from the CLI. There is no sign-in UI or token refresh yet.

Provide `PINTEREST_ACCESS_TOKEN` through a private runtime environment. Never paste the token into chat, commit it or pass it as a command argument. Run live mode in a private terminal without transcripts or output redirection.

```sh
.venv/bin/real-studio pinterest live
.venv/bin/real-studio pinterest live --board-id 123456789 --limit 20
```

Live mode requests authorized board names and IDs or Pin titles and Pinterest source links. Results are transient. Use fresh reads, never feed returned data to a model or use it to populate the offline library. The [developer guidelines](https://policy.pinterest.com/en-gb/developer-guidelines) restrict retention and automated extraction. The app makes no writes to Pinterest. Use your own or independently licensed originals for production.

If the token expires, renew it through the provider. Check permissions after a 403. Stop after rate limiting. Manual link collection remains available. The live adapter has been tested against simulated responses. A consenting account test is outstanding.

## Stock footage alternatives

[Pexels currently pauses issuance of new keys](https://help.pexels.com/hc/en-us/articles/900004904026-How-do-I-get-an-API-key). [Pixabay documents video search](https://pixabay.com/api/docs/) but new account access has not been confirmed. Recheck availability when implementing stock search. Continue with locally supplied media and permission records when either provider is unavailable.
