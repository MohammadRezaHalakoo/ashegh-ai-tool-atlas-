# Public tool intake review contract

The six review lenses are indicator tooling, trading research utilities, lawful book references, offline strategy experiments, language learning, and AI-assisted content creation. These lenses supplement the existing discovery taxonomy; they do not change the reviewed catalog or the publishing workflow.

- **Source scout:** use a public canonical URL, source file, exact release/commit and an upstream license link. Deduplicate across public catalogs, queues and open PRs. No private registries, private notes or private test results are accepted as input.
- **Executor:** when appropriate and separately allowed, run a bounded offline fixture without accounts, credentials, private sources or network. Do not install unreviewed packages automatically.
- **Evaluator:** record source-only versus actual runtime and positive/negative controls. A completed example is not a commercial, accuracy, performance, security or suitability claim. Unrun checks must be labeled NOT_RUN.
- **Editor/reviewer:** new records land in the manual review queue, never the published catalog automatically. Require human review, exact-head CI, source/privacy checks and a rollback path before promotion.

Per-lens controls: closed-input stability for indicators; gaps, timestamps and duplicates for developer trading utilities; publisher/author rights for books; time-disjoint replay for strategy research; bilingual reference answers for language learning; rights, format and deterministic sample checks for content. No live trades, orders, investment claims, copyrighted mirrors, customer information or publication automation.

This is a documentation-only review contract. No publication, pipeline activation or candidate approval is implied. Roll back by reverting this change.
