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
