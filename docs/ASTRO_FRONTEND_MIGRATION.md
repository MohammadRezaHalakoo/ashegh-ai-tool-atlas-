# Public Atlas static frontend migration — candidate checkpoint

## Scope and architecture
- Existing Atlas frontend blueprint `frontend-react-ts` and static SEO principles: product-stream owns interactive catalogue, platform owns build/artifact, enabling owns independent accessibility/security acceptance. Actual reviewer not assigned; self-review is not independent.
- Astro static HTML for the two catalogue shells. The stable Python generator continues writing public profiles and sitemap. Existing comparison, ecosystem/graph, bootstrap, semantic and free-API pages are carried through without rewriting. No database, backend, private inventory or additional external requests.
- Typed React card-result island (not a synthetic badge): actual list of matching records, source evidence, internal links, and accessible labels rendered by React after catalogue opens; original filter, query, URL state, pagination and metadata/evidence validation logic remains canonical. Normal homepage only loads the small deferred loader. If React fails to load, the existing renderer remains available.
- Existing CSS, typography, visual identity and responsive landmarks retained. Tailwind/shadcn deferred: importing utility styles into the existing fully shared design system without a component need would add churn and risk; no claim of installation/use. Further typed migration of whole filter controls, compare/graph and profile source templates is follow-up, not completed by this checkpoint.
- Build uses pinned Astro 7.5.3, @astrojs/react 7.1.11, React/DOM 19.3.1, TypeScript 7.1.2. Build-time Node 24, no server runtime. npm install lifecycle scripts disabled. Dedicated lockfile. Existing CommonJS browser test helpers remain unchanged.

## Local evidence (baseline main 30638ea46599f43f803d37cad3abea3f83d5f795)
- Actual `npm run typecheck` exit 0.
- Actual `npm run build` exit 0; two generated static routes.
- Actual `python -m unittest discover -s tests -v`: 86/86 PASS after ensuring the root package does not force ESM for existing helpers.
- Actual package overlay: 2,049 unique public IDs, 2,064 unique sitemap URLs all mapped to real static files. 2,091 legacy files unchanged byte-for-byte, including all 2,049 independently linked tool profiles; only two catalogue HTML shells changed and four compiled JS files added. Source registry unchanged. Local optional semantic runtime absent; source assets preserved, existing Pages build step unchanged.
- Uncompressed compiled JS: deferred loader 2,600B; card component 1,421B; React client chunks 217,862B + 1,916B. Runtime download is restricted to catalogue demand, but this is additional overhead compared with previous vanilla JS. Speed improvement is not demonstrated.
- Browser launch attempt failed because installed Chromium wrapper targets missing binary; official Playwright shell download returned 403. Local browser, axe, field LCP/INP/CLS NOT_RUN. Dedicated CI compares baseline and actual built package at five widths with real browser and axe; not a claim of field performance. Hosted workflow must pass, plus independent review before any production merge.
- Public-only package overlay is checked in existing Pages pipeline after canonical profile generation and before artifact upload. Original source/evidence data schema unchanged. Existing Pages deploy must never be treated as already live on a draft.
- Release HOLD pending exact-head hosted CI, functional and accessibility parity, independent approval, and measured performance review. Roll back by closing the draft or reverting this isolated migration commit before deployment; original HTML sources remain intact.

## Reproduce
```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run typecheck
python scripts/build_tool_pages.py
npm run build
python scripts/prepare_astro_candidate.py --prepare --stage /tmp/atlas-candidate
python scripts/test_astro_migration_browser.py --candidate /tmp/atlas-candidate --receipt /tmp/astro-browser-receipt.json
```
For browser acceptance install pinned Playwright 1.62.0 Chromium and axe-core 4.14.1 as in the dedicated CI; use an actual available executable. Do not copy private source or publish unvalidated output.

## Candidate v3 follow-up
Initial local checkout has an expanded static graph route. Astro pre-renders the graph shell and island; the graph is now an actual typed React explorer (source validation, node/relation/query filters, SVG, evidence ledger, URL restore and exact JSON export). Catalogue quick category filters and pagination controls are now also React components. Original filter search/evidence decision algorithms remain intentionally unchanged; vanilla input/select localization and loading/error logic remain retained, not a rewrite. Comparison, bootstrap, semantic search and all 2,049 evidence profiles keep their original working implementation and canonical generated static packaging, not fictitious React ports. The frontend build is now Astro; no unnecessary new dependencies in already static pages.

The first candidate's local browser failed because its test used the wrong directory input selector; corrected to the actual existing `#search`. The built-site test then passed in real Chromium. An approved available pinned Chromium 158.0.1 executable plus axe-core 4.14.1 provided a subsequent local acceptance path, without requiring the unavailable system binary. Actual v3:
- TypeScript typecheck and Astro build exit 0; **three** static routes.
- 2,049 unique rows and 2,064 unique sitemap URLs all map to existing files. **2,090** existing files preserved byte-for-byte, all tool profiles and public data included. Only three route HTML files replaced; eight compiled assets added. No data modification.
- Five viewport widths 320/360/390/768/1280: 7 catalogue + 5 graph states per width, matching legacy content/link values, keyboard language and pagination, RTL, graph direct entity/relationship filtering, URL restoration, verified identical filtered export, unknown private node rejected. Actual zero axe violations on tested catalogue and graph state in all five widths. Additional width-390 test includes keyboard quick category selection and root query-route parity (8 catalogue states).
- Real local lab cumulative layout shift median across these five width samples improved after early prepaint and reserved initial catalogue layout: home 0.132→0.014; catalogue 0.179→0.008. Local LCP medians home 500→312 ms; catalogue 376→180 ms. These are short local lab samples on a shared machine, not representative field Core Web Vitals or guaranteed speed. INP not measured; React adds ~222KB catalogue and ~3.2KB home transfer in sampled lab. Initial v1 catalogue payload and layout shift were worse; not concealed. The revised candidate only is recommended for additional exact-head hosted checks/independent gate, not deployed.
- Source receipts: `docs/reviews/ATLAS_ASTRO_BROWSER_20261228.json`, `docs/reviews/ATLAS_ASTRO_BROWSER_EXTRA_20261228.json`, `docs/reviews/ATLAS_ASTRO_PACKAGE_20261228.json`.
- Hosted v1 existing checks 9/10 successful; dedicated migration browser gate failed before corrected selector. Exact updated head hosted result must be verified; no merge or production acceptance here.
- Additional local exact package check with optional semantic runtime built: `bash scripts/build_semantic_runtime.sh` succeeded (56 pinned dependencies installed without lifecycle scripts, 2 MB browser runtime bundled, two WASM files generated, no model weights fetched). Overlay package with runtime again preserved canonical data/routes and existing runtime bytes; receipt `docs/reviews/ATLAS_ASTRO_PACKAGE_WITH_SEMANTIC_20261228.json`. Semantic inference was NOT_RUN; this verifies runtime build/packaging only.

## Supply-chain remediation before release
Initial `npm audit --omit=dev` reported 6 vulnerability summaries (2 high, 4 moderate) via Astro's build-only SVG optimizer dependency chain (SVGO 4.1.0 > css-select 6.0.0, css-what 7.0.0, domutils 3.2.2). No identifiers for the affected packages observed in shipped browser assets. Do not ignore these findings or force a framework downgrade. Narrow scoped overrides pin css-select 7.0.0, css-what 8.1.0 and domutils 4.1.2 under SVGO; Astro, SVGO and React versions remain the same. Clean `npm ci --ignore-scripts` PASS; full npm advisory query 0 findings (exit 0), direct SVG CSS selector/optimization fixture PASS, typecheck/build PASS. All 11 Astro output files byte-identical to the browser-tested v3 artifact. Advisory result is point-in-time, not general security certification. CI and Pages now gate high/critical advisory matches and repeat the bounded SVG fixture. See `docs/reviews/ATLAS_ASTRO_SUPPLY_CHAIN_20261228.json`.
