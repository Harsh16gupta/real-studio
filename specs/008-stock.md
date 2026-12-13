# 008 · Optional stock search

**Objective and scope** — Add one provider at a time behind a common search interface. Start with offline fixtures and a manual file path.

**Dependencies** — Specifications 002, 003.

**Input and output** — Action, orientation, duration and shot brief yield a bounded shortlist with attribution, original URL, provider ID, dimensions and license evidence.

**Behavior** — Review current terms and key availability first. Implement targeted Pexels and Pixabay adapters separately. Cache responses only as permitted, obey provider limits and fetch a selected original only on request. Keep credentials out of URLs in logs. Pinterest uses its own separate path in 006.

**Acceptance** — With no key or a rejected request the local pipeline continues. Selection feeds intake with source information. No bulk harvesting or automatic clearance. Track fixture and live verification per provider.

**Tests** — Mock empty, expired, rate-limited and malformed results. Inspect redacted logs and cache expiry. Verify a permitted selection per available provider before claiming live support. See [access notes](../docs/pinterest.md).
