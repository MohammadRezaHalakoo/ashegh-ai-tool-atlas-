# Atlas Universal Project Bootstrap & Native Skills
[Open the bilingual configurator](../project-bootstrap/index.html).

This is a public educational capability guide, not a software distribution, benchmark, security audit or installation service. v1.1 describes the reviewed lifecycle concept. Public users supply their own reviewed local Skill folders; private packages and data are not included. v1.2 unified lifecycle CLI (init, resume, doctor, sync, audit, benchmark) is a roadmap.

1. Select new or resume, project profiles, absolute project path and independently reviewed local skill folder.
2. Review generated Linux commands; the copy/install step is commented and requires explicit approval.
3. Start a fresh Codex session and check /skills. Explicit invocation and task evidence are separate from discovery.
4. Use small context, selected skills, existing project policy, bounded retries and checkpoints. Verify task results and measure genuine telemetry against a fixed baseline.
5. The configurator runs locally in the page; no cloud requests, install execution, inference or credentials.

## فارسی
نوع پروژه و پروفایل‌ها را انتخاب کنید. مسیر پروژه و پوشه Skill بررسی‌شده را وارد کنید. دستور نصب کامنت‌شده را پس از بررسی مجوز، امنیت و وابستگی‌ها اجرا کنید. در جلسه جدید Codex از /skills استفاده کنید و شواهد فراخوانی و اجرای واقعی را جداگانه ثبت کنید. v1.2 صرفاً نقشه راه است؛ بسته خصوصی منتشر نشده است.

Public references: [Codex skills](https://developers.openai.com/codex/skills), [AGENTS.md](https://developers.openai.com/codex/guides/agents-md), [Agent Skills specification](https://agentskills.io/specification), [Context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), [Harness evaluation](https://developer.nvidia.com/blog/tracing-agent-harness-behavior-with-nvidia-nemo-relay).

## 2026-12-20 — Bootstrap design-system integration
Reused the published Atlas forest/cream/mint theme, compass brand, navigation, subhero, field/card/button components and responsive layout. Added translated navigation and RTL prompt handling; generator and deterministic regression checks updated. No profile, registry, command logic or runtime status changed. Local Python/Node checks passed; verify exact-head CI and live deployment before declaring release. Rollback: revert this isolated design commit.

Live browser smoke revealed a stale shared CSS cache after Pages deploy. Bootstrap generator now emits a content-hash CSS query version; regression test verifies the exact hash.


## 2026-12-20 — Public acceptance guidance

The bilingual Bootstrap adds a scope-only acceptance card in the existing design. It separates locked installation, native discovery, demonstrated invocation and production acceptance. The three exercise types are illustrative; no internal paths, inputs, receipts, token results, or installer bundle are published. Rebuild the public page deterministically.
