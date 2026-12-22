# Phase 5 — Project Intelligence / Native Skills preparation

Base: Phase 4/Spec Kit candidate PR #85, head 642c7320a30bdb9553ddbbc69f7d064abb504f89. This is a local isolated preparation, not a released change, and must be rebased on accepted Phase 4.

- Extend the existing bilingual Project Bootstrap, not a new route. Twelve role-based candidate references: seven have a historical public pin (including Spec Kit), five have no recorded public pin. Source evidence links and root terms are bounded to the recorded revision; selected install version remains NOT_SELECTED.
- Target host, compute, data sensitivity and network restrictions generate review flags, not compatibility verdicts. CPU, offline, private data, skill discovery and absent evidence are explicitly surfaced. No input leaves the page.
- Spec Kit is optional, role-scoped and source-bound: constitution → specification → plan → tasks → review/tests. No command execution or automatic installation.
- JSON is a non-executable review draft, no install authority, no runtime/security or compatibility claims. Existing candidate-role overlap warning and manual review gates retained.
- Local tests: 69 Python unittest cases, including Node bootstrap assertions covering pins, environment normalization, conditional review flags, role scope and SDD. Browser/axe, exact-head CI, PR, merge and actual Pages release are NOT_RUN.
- Next: verify current accepted Phase 4, rebase only changes, add browser/axe acceptance for bilingual controls, state preservation and data boundary, CI and stage-gated deployment. No private data.

CI run 51120819951 reported axe label-content-name-mismatch on language switch after RTL transition. Corrected accessible name to contain visible label in both locales, added two browser assertions, regenerated page and reran all 69 local tests successfully. Exact corrected-head browser gate pending.
