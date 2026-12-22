# Atlas Phase 1 & Phase 2 acceptance checkpoint — candidate
Base public HEAD fe2678acc9723ee6877f955d2ce8651ca61c5f2d (401 public profiles, 24 categories).
Do not mark Phase 1 accepted before independent search holdout and real browser QA. Source-only public data; original catalogue IDs, API manifest and source metadata remain intact.

## Phase 1
- Actual English/Persian catalogue labels and UI preference, RTL/LTR, progressive rendering 36 per page with explicit total and load more, keyboard focus, query/URL state, strict filters and evidence-backed alternative-category suggestions. Source descriptions kept in original language. Shared page-navigation localization and Bootstrap preference; per-field evidence text remains source summary, not fabricated translations.
- Default evidence-relevance on active query, deterministic bilingual source matching and evidence explanation. Strict facets for license, archive, pinned/documented scope, deployment and platform drawn only from documented public evidence. Unknown explicit. Compact public facet index rather than loading full evidence sidecars in catalogue.
- Frozen development set: 22 original and 24 bilingual editorial queries; first measured improvement (20/20 supported Hit@5, 4/4 unsupported abstentions; development, not independent). First separate blinded holdout of longer queries FAILED: 2/15 positive Hit@5, mean anchor top-5 recall 13.3%, five unsupported abstentions. Preserve the receipt; generic long-query repair in progress, no false completion.
- New required read-only GitHub Actions browser QA pinned Playwright 1.62.0 and axe-core 4.14.1. Four CSS viewport widths, EN/FA, keyboard, overflow and sampled automated WCAG checks, artifact with local lab navigation. Actual CI status pending at this checkpoint. Automated checks not manual WCAG certification or field Web Vitals.

## Phase 2
- Existing public receipt pipeline: 25 public receipts, 1,212 rows, 444 valid accepted rows across 366 public IDs; 292 with recorded documentation and 365 root terms files; 35 without a validated historical pin. Preserve alternate valid revisions and reject hash conflicts; root and component licenses separate.
- Independently checked pinned upstream documentation of 48 public profiles, 122 explicit field-level claim summaries. Unknown fields in remaining profiles clearly labeled, not inferred from category. Combined unique historical/new pin coverage 376/401; 25 without a validated pin; 353 profiles without this additional field-by-field claim review. No source text, code or assets copied.
- Rich existing profile pages: pinned evidence file and commit IDs, separate documentation dates and GitHub metadata dates, limited provenance history, root terms scope, deployment, platform, hardware, model, requirements, limitations, documented release/maintenance fields; unknown and NOT_RUN explicit. This isn't license/runtime/security proof.
- Existing private repo separately extends claim_evidence with scope/age/source flags; private registry untouched; never export private evidence.

## Validation / rollback
Local Python suite 63 tests (plus Node state assertions) passed before latest search repair. Preserve 401 IDs and 413 sitemap routes; public catalog data and API sections untouched. All code and generated pages from existing builders, no parallel architecture, no auto-install. Exact-head CI and release proof required; revert isolated implementation PR to roll back.
