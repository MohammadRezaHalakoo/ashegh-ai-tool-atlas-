# Public ecosystem reconciliation

The [ecosystem index](../ecosystem/index.html) is generated entirely from
`data/public_examples.json` and `data/free_ai_model_api.json` at build time.
All non-empty categories link to actual filters in the existing tool directory.
The existing Atlas type, colours, responsive grid and navigation are shared.

- `data/public_examples.json` is the authoritative publication manifest; source
  snapshots, the promotion audit, manual candidate queues and discovery metadata
  are not alternative publication lists.
- The API catalogue is a separate dataset: current account access, pricing and
  runtime are not proven by a documented endpoint. The provider watchlist and
  community discovery candidates are not deployed.
- The public Bootstrap is guidance, not a native installation or a package release.
- Five newly admitted reference profiles have independent public evidence in
  [the pinned receipt](reviews/ECOSYSTEM_PUBLIC_SOURCES_2026-12-20.json).
- Scope mapping: [domain crosswalk](PUBLIC_DOMAIN_CROSSWALK.md).

Rollback: revert this scoped public PR; catalogue and sitemap rebuild together.
