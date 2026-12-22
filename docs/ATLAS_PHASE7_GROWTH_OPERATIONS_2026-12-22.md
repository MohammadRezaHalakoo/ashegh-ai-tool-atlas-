# Atlas Phase 7 — Growth, discoverability, and operations

Base: public main `df0df1f1daa36920fdbd82418f042f458e7bcc73` (Phase 6 release). Preserve 401 public tools and all original routes. No private catalogue data, telemetry, paid API, tracking scripts, or publication of user submissions.

## Implementation
- One static, bilingual topic hub for six engineering tasks, with 18 existing profile links, scope-aware criteria and related comparison/bootstrap guides; visible without JavaScript. Home, directory, ecosystem and sitemap link to it. This is navigation, not a ranking or recommendation engine.
- Canonical and unique route descriptions on the four surfaces with missing metadata; all sitemap routes must resolve to static files with exact canonical URLs and nonempty descriptions. Existing robots/sitemap retained, new route included. No artificial `lastmod`, structured ratings, search-engine submission or indexing claims.
- Freshness groups actual observed dates, not upstream release dates or build timestamps. The contribution form asks for exact revision/date, license/scope and review boundaries; human review is still required. No submission is sent by these changes.
- Existing operations health now checks nine public routes, sitemap membership, canonical/description and source snapshot coverage. Public Pages requests use no credentials. Freshness prints unknown and older-than-seven-day counts; absence of any current date fails the gate. Prior scheduled-workflow checks and deduplicated issue handling are preserved.

## Acceptance
- Local unit suite (including generated route/canonical checks), and dedicated four-width browser/axe tests via PR CI.
- After exact-head CI and authorized merge: Pages workflow success and actual topic guide, profile navigation, and freshness/form link verification. Observe the next scheduled health run separately. No independent proof of search ranking, AI answer citation, website traffic, seven-day uptime, candidate approval, or runtime/security assurance.
- Rollback: revert only the phase PR and let normal Pages deployment regenerate public surfaces.
