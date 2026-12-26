# Catalogue priority P0

Baseline source: `f6a5455b33acfbadd173c2714e3362d05ccff07a` (W71 plus daily discovery queue). Catalogue: 1,802 public references; 1,817 sitemap routes.

## Scope
- First interactive region: search, category, sort, advanced filters and result count. Quick filters follow the result summary.
- Three oversized resource presentations become a compact, keyboard-reachable toolbar after results. The eleven pre-existing domain links remain visible in three named groups. A results-adjacent jump button focuses the resources heading without changing catalogue URL state.
- Catalogue-only hero spacing and mobile filters are compressed; existing compass/green/cream identity, ordinary home, profiles and Bootstrap preserved.
- Persian links retain the selected language. Existing lexical search, evidence filter, sorting, pagination, compare, keyboard and source links are unchanged.

## Acceptance
- Existing 78 unit tests, including the byte-exact search-core contract.
- Existing browser smoke/facets and actual Chrome before/after gate at 320, 390 and 1363px, EN/FA, home #catalogue and direct directory.
- Before/after geometry, screenshots, no horizontal overflow, scoped axe WCAG-tag violations zero, real Whisper search and zero-result/reset, focusable resource jump and domain navigation.
- Public registry, facets, pins, and sitemap must be byte-identical to the baseline. This change does not add tools, install anything, or assert runtime capability.
- The CI artifact is the browser evidence; no design-score or full WCAG certification claim.
