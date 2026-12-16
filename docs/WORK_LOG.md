# Work log

2026-10-19 P0–P2 operational hardening: daily candidate metadata evaluation (review required, no unverified publication), GitHub Actions health check with deduplicated issues, public contributor PR template, operations runbook and CI tests. Public directory remains 24 reviewed source-link examples. Outstanding: observe first scheduled daily executions and 7-day uptime; independent benchmark and editorial promotion cannot be claimed. Do not copy private research registry data. All edits to this project must update continuity notes.

## 2026-10-20 — 24-domain discovery expansion and scheduled run verification
Expanded public GitHub discovery from eight to 24 topic domains with rate-limit-conscious delays, retries and failure gates. Updated eligibility taxonomy and tests. Checked actual GitHub Actions: Pages scheduled run succeeded 2026-10-19; operations health scheduled run failed, with the failure Issue step succeeding. No successful scheduled discovery or source-metadata runs were observed yet; do not assert daily end-to-end automation is validated. Do not declare v1.0.0 complete until first full scheduled chain, 7-day reliability, review of new entries and remaining release acceptance criteria. No private registry data exported.

## 2026-12-09 — Creative UI manual intake
- Added two source links to the unreviewed manual queue; one is a commercial vendor link, not GitHub. See `data/intake/creative-ui-sources-2026-12-09.md`. No reviewed promotion, third-party execution, or Pages change.

## 2026-12-10 — RealCreativeX release metadata refresh
- Updated the unreviewed RealCreativeX reference to Beta 7 (upstream commit `0ec6bf5d2b082d8cc304cabd64075cc0277c0759`). The publisher still reports an unsigned installer and unverified clean Windows install/launch; the release archives do not include the desktop application source. No installation, license approval, review promotion, or change to published listings. Rollback: revert this refresh commit.

## 2026-12-11 — Code-graph tools
- Recorded GitNexus and related tools as source-linked references; only GitNexus ran on a synthetic fixture. See `data/intake/code-graph-sources-2026-12-11.md` for license, scope, results and limitations. No change to editorial promotion or production configuration.

## 2026-12-11 — Language-learning source candidate
- Added Anki to the manual, unreviewed queue only. It complements spoken practice with spaced recall; it is not a conversation or pronunciation tutor.
- [Official release 26.11](https://github.com/ankitects/anki/releases/tag/26.11), [pinned README](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/README.md), [pinned license](https://github.com/ankitects/anki/blob/3bd448040c3dd432134fa2e0284dd9a703b0b726/LICENSE), [upstream advisories](https://github.com/ankitects/anki/security/advisories). Root AGPL-3.0-or-later; other components have separate terms.
- Expected/observed: one new canonical entry, no previous queue records changed, no reviewed catalogue changes. Duplicate, mismatched source, archived and promoted-status controls exercised; 8 metadata checks passed. Application runtime NOT_RUN; dependency and advisory applicability review pending. No deck import, installation, account, sync or deployment.
- Next optional check: compare recall of ten synthetic bilingual phrases against a plain list; no microphone or personal data. Rollback: revert this intake commit.

## 2026-12-11 — Persian subtitle source candidate
- FarsiSub v1.8.0 was added to the unreviewed manual queue. [Release](https://github.com/kterfan/farsi-sub/releases/tag/v1.8.0), [source README](https://github.com/kterfan/farsi-sub/blob/10ef458da47c932d04b13c4c0f3b216a81905332/README.md), [MIT root license](https://github.com/kterfan/farsi-sub/blob/10ef458da47c932d04b13c4c0f3b216a81905332/LICENSE), [upstream advisory page](https://github.com/kterfan/farsi-sub/security/advisories).
- Expected and observed: one canonical new entry, no changes to existing entries or reviewed catalogue. Valid metadata accepted; duplicate, wrong-origin, archived and promoted-status cases rejected. Runtime NOT_RUN; installer, bundled dependencies and model weights not approved or reviewed.
- Next: if permitted, test on synthetic Persian speech for half-spaces, mixed-direction punctuation and monotonic SRT timecodes. Rollback: revert intake commit. No install, model download, account, media upload or publication.

## 2026-12-15 — Ten AI-agent source candidates
Added ten unreviewed upstream sources to the manual queue; see `data/intake/ai-agents-2026-12-15.md` for pins and license links. Catalogue, Pages and workflow configuration unchanged. Runtime NOT_RUN; revert the intake commit to roll back.

## 2026-12-15 — Design and engineering skill intake
Nine verified upstream references added to the manual unreviewed queue; existing entries preserved. Twelve metadata controls passed. No runtime, catalogue, Pages or workflow change.

## 2026-12-15 — UI design screenshot intake
- Recorded Unslop, 21st MCP, Hallmark, Astryx and Hairline as five metadata-only candidates after deduplication and pinned upstream source/license checks. 21st MCP is on hold for connection; the proxy license does not apply to service or component rights. No public promotion, deployment, installation, or runtime verification. Revert this intake commit to roll back.

## 2026-12-16 — Public queue evidence screen
- Screened 762 source rows (676 automatic, 52 general, 34 skills); separately queried 156 unique GitHub roots. The [row-level receipt](reviews/PUBLIC_QUEUE_SCREEN_2026-12-16.md) records first-pass outcomes and next evidence without new promoted entries, runtime claims, or private input. The five entries in draft PR #37 still require editorial review. No Pages change. Rollback: revert these documentation commits.

## 2026-12-16 — Screenshot source intake
- Added Cursor Plugins, Strata and Rusty Teams to the manual candidate queue. Refreshed Archify evidence in place and added pinned evidence for the existing grad discovery entry without duplicating it. [Intake record](reviews/SCREENSHOT_INTAKE_2026-12-16.md). No runtime, catalogue or Pages change.
