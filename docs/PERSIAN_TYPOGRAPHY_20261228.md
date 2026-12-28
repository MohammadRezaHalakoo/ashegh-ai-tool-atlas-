# Persian typography refinement — public Atlas

## Scope and design
Exact previous release: `d77d2e9437ba0d5d7427a6cc34ac29786d379e3e`. Preserve the existing forest/mint/cream palette, compass, navigation, content, data, filter and graph behavior, canonical routes, English serif editorial hierarchy, and optional semantic pipeline. No database or package additions.

Use the existing official self-hosted Vazirmatn 33.003 variable WOFF2 (111,152 bytes; SHA256 `4e3fa217d38fdafc1fea4414ceb58ca5e662cf0ab5fa735a8c8c20e8b42cad92`; original SIL OFL 1.1 and AUTHORS assets unchanged). Do not use a remote font CDN. A Unicode-range face alias uses those same bytes for Arabic-script glyphs in unlabeled Persian fragments of otherwise English evidence headings; Latin glyphs still use Georgia/serif. Explicit mixed Persian spans get suitable weight and line-height. No new font artifact.

The design system has a Persian-only hierarchy: body leading 1.78; main headings 780 and 1.34 leading, section headings 720 and 1.4 leading; calmer 650-weight inputs/labels/navigation actions; card body 15.5px/1.78 and explanatory metadata 13.5px/1.62, responsive controls 14–15px. The mobile directory hero is slightly shorter in size but stronger in weight. Maintain the existing compact catalogue journey and legible split with English source names.

## Local actual evidence
- Clean pinned offline install, TypeScript typecheck and Astro build pass. Existing 86 unit tests passed before the final isolated mixed-script alias; final typography-specific test run and full hosted CI are release gates.
- Real Chromium before/after five widths 320/360/390/768/1280: 10 Persian home/catalogue cases and six desktop/mobile Bootstrap, mixed graph, English heading cases pass, with zero axe findings across the 14 scoped accessible Persian/mixed states. Additional two static profile cases verified Arabic glyph face loaded in the mixed title, exact visible text unchanged. Actual WOFF2 font response 200 and font face loads; no overflow. Virtual lab, not accessibility certification.
- At 390px catalogue: heading 28px/500→26.4px/780, line-height 35→35.6px; body cards 14.72→15.5px, line-height 25→27.6px; metadata 13→13.5px, leading 18.9→21.9px; labels 13.44→14.4px, weight 750→650. Search starts at 420px, summary ends at 712px within 844px viewport. At 320 search starts at 492px, summary ends at 784px within 844px. Layout grows modestly for legibility; no claim it is more compact or faster. English home Georgia heading family/weight/size unchanged.
- Inspected before/after actual 390px and 1280px screenshots; maintain green visual identity and dense but readable dashboard. Candidate screenshot includes the keyboard focus-visible ring intentionally from focus check.
- Data and routes preserve 2,049 unique tool IDs and 2,064 unique sitemap URLs. All 11 Astro output files remain byte-identical to previous live-tested release; optional semantic runtime carried through from same locked build. Only shared CSS and generated Bootstrap stylesheet-version query intentionally change. Current live pinned-evidence bytes exactly matched generated candidate; no registry/data/source changes.
- Receipts in `docs/typography/`, intentionally separate from source-document `docs/reviews/` registry inputs. Browser CI now tests the actual built candidate typography in all five widths and representative mixed-profile routes.

## Release gate
Exact-head hosted migration/browser/security regressions and independent review, then actual Pages deploy readback of CSS SHA, font SHA, 2,049 rows and 2,064 sitemap URLs. No field speed, SEO rank, native install or security certification claim. Roll back by reverting the isolated typography change; original font and application code retained.
