# Free AI Model & API Atlas

Snapshot: 2026-12-20. **Reference-only; no inference requests or API keys tested.** This is a separate provider/model registry, not a second tool repository inventory. No zero-cost or production-use guarantee.

## Official provider references

| Provider | Status | Quota / conditions | Source |
|---|---|---|---|
| NVIDIA NIM | PROTOTYPE_FREE_ENDPOINT | Model-specific trial availability; quota and account eligibility unknown. | [Evidence](https://build.nvidia.com/models) |
| OpenCode Console | PROMOTIONAL_FREE | Rotating free IDs; check input and output pricing and account availability before use. | [Evidence](https://opencode.ai/docs/console/models) |
| OpenRouter | FREE_VARIANTS | 20 RPM and 50 requests/day without credit purchase; only :free variants; limits and provider availability may change. | [Evidence](https://openrouter.ai/collections/free-models) |
| Groq | FREE_PLAN | Model-specific limits; actual account quota must be checked. | [Evidence](https://console.groq.com/docs/rate-limits) |
| Cloudflare Workers AI | FREE_ALLOCATION | 10,000 neurons/day on Workers Free; some frontier models require paid billing; account-scoped endpoint. | [Evidence](https://developers.cloudflare.com/workers-ai/platform/pricing/) |
| Google Gemini | FREE_PLAN | Eligible free-tier projects; model-specific limits and regional terms; extra features may cost money. | [Evidence](https://aistudio.google.com/docs/pricing) |
| Z.AI | FREE_PLAN | Selected Flash models only; other models billed. Quota and eligibility unverified. | [Evidence](https://docs.z.ai/guides/overview/pricing) |
| Cerebras Inference | TRIAL_CREDITS | One-time $5 trial credit, expires after 30 days; verified payment method required. Not a recurring free plan. | [Evidence](https://inference-docs.cerebras.ai/console/account-billing) |
| Alibaba Cloud Model Studio | NEW_USER_QUOTA | Selected models: 1M initial tokens in Singapore international region, 90 days; paid overage possible. Free Quota Only setting must be independently verified before use. | [Evidence](https://www.alibabacloud.com/help/en/model-studio/model-pricing) |

16 additional reports (including two non-API exclusions) remain in `data/free_ai_api_provider_watchlist.json`, which is not packaged into the public site. They require official-source review before publication.

## Provider-specific model IDs

| Provider | Model ID | Input modalities | Context | Tool calling | Intended evaluation | Evidence |
|---|---|---|---|---|---|---|
| nvidia | `moonshotai/kimi-k3.1-pro` | text, image | 1M | Documented | Architecture, coding, agentic workflows | [Official](https://build.nvidia.com/moonshotai/kimi-k3_1-pro/build) |
| nvidia | `minimaxai/minimax-m3.1-flash` | text, image, video | 262K | Documented | Coding, UI review, agentic workflows | [Official](https://build.nvidia.com/minimaxai/minimax-m3.1-flash) |
| nvidia | `nvidia/nemotron-3.5-super-vl-120b-a12b` | text, image, video | 262K | Documented | Coding, vision, reasoning, documents | [Official](https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b) |
| nvidia | `stepfun-ai/step-5-preview` | text, image | 1M | Documented | Multimodal reasoning and tool use | [Official](https://build.nvidia.com/stepfun-ai/step-5-preview/build) |
| nvidia | `nvidia/nemotron-3.5-lightning-30b-a3b` | text | 1M | Documented | Fast agent tasks and routing | [Official](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) |
| opencode | `deepseek-v4.1-flash-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `nemotron-3.5-super-vl-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `nemotron-3.5-lightning-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `flint-v1.1-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `mimo-v2.6-flash-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `hy4-flash-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `subq-savant-1.4-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `tidepool-alpha-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| opencode | `iceman-free` | Unknown | Unknown | Unknown | Coding / agent evaluation candidate; capability and quota recheck required | [Official](https://opencode.ai/docs/console/models) |
| groq | `openai/gpt-oss-120b` | Unknown | Unknown | Unknown | Text and coding evaluation candidate; free plan lists 10 RPM and 100 RPD; verify account | [Official](https://console.groq.com/docs/rate-limits) |
| groq | `openai/gpt-oss-20b` | Unknown | Unknown | Unknown | Text and coding evaluation candidate; free plan lists 10 RPM and 100 RPD; verify account | [Official](https://console.groq.com/docs/rate-limits) |
| groq | `qwen/qwen3.8-27b` | Unknown | Unknown | Unknown | Text and coding evaluation candidate; free plan lists 10 RPM and 100 RPD; verify account | [Official](https://console.groq.com/docs/rate-limits) |

OpenRouter's [free router](https://openrouter.ai/docs/cookbook/get-started/free-models-router-playground) is a dynamic route, not a pinned model. Verify exact model prices before each use. Never fall back to a billable model.

## Discovery and acceptance
- Existing daily GitHub discovery gains `topic:free-llm-api`; its results are candidates, not evidence that a specific API is free.
- Monitor provider model lists, release notes, pricing and terms; Models.dev, FreeLLM GitHub and public community discussions on Reddit, X, Hugging Face and other lawful public sources can seed discovery. Reconcile canonical provider + exact served model ID. Community claims alone never establish current price, permission or capability.
- Record source URL, date, free-tier type, region, account requirements, context, modalities, tool calling, output price, quota, expiration, privacy and license. Null means unknown. Recheck before any use. Retain removed/changed offers as historical records, not available models.
- Prohibit unofficial reverse-engineered chat endpoints, shared/leaked keys, rate-limit circumvention, paid fallback and private prompts. API trial != open weights != free production rights.
- OpenCode integration: consult [current provider docs](https://opencode.ai/docs/providers); use exact provider ID, native or compatible API and local environment keys. No credentials in the registry. Never automatically activate a candidate. Validate using synthetic text/image/tool-call tests only after explicit account and cost checks.



### Metadata watch addition
Daily discovery now also runs a keyless GET-only collector against the documented Models.dev catalogue, OpenRouter model metadata and FreeLLM community status JSON. It records explicitly zero input/output model prices as **unreviewed candidates**, not approved endpoints. It never calls model inference or promotes entries. Any source/schema failure preserves the prior queue; the step warns without blocking the existing GitHub discovery. Queue: `data/free_ai_api_discovery_candidates.json`. Initial state NOT_RUN; fixture tests only, actual scheduled run still needs confirmation. Community data is never proof of current price. Pages does not package the candidate queue.


## Phase 2 — documented endpoint additions (2026-12-20)

19 additional exact provider/model IDs; alternative provider routes are distinct, not duplicate weights. No inference or account validation. Total 36 model routes. Cerebras and Alibaba are trial/quota offers, not recurring free services. Direct Z.AI GLM 5.3 Flash is not classified as free; NVIDIA prototype access is separate. Deprecated Inkling is excluded. Qwen3 Coder Flash on Alibaba is not included as a free offer. Google regional terms must be checked.

| Provider | API model ID | Access | Context | Input | Official source / price |
|---|---|---|---|---|---|
| nvidia | `thinkingmachines/inkling-2-mini` | PROTOTYPE_FREE_ENDPOINT | 1M | text, image | [Model](https://build.nvidia.com/thinkingmachines/inkling-2-mini) |
| nvidia | `thinkingmachines/inkling-2-small` | PROTOTYPE_FREE_ENDPOINT | 1M | text, image | [Model](https://build.nvidia.com/thinkingmachines/inkling-2-small) |
| nvidia | `poolside/laguna-xs-2.1` | PROTOTYPE_FREE_ENDPOINT | 262K | text | [Model](https://build.nvidia.com/poolside/laguna-xs-2.1) |
| nvidia | `nvidia/nemotron-3-ultra-550b-a55b` | PROTOTYPE_FREE_ENDPOINT | 1M | text | [Model](https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b) |
| nvidia | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | PROTOTYPE_FREE_ENDPOINT | 262K | text, image, video, audio | [Model](https://build.nvidia.com/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning) |
| nvidia | `z-ai/glm-5.3-flash` | PROTOTYPE_FREE_ENDPOINT | 1M | text, image | [Model](https://build.nvidia.com/z-ai/glm-5.3-flash) |
| google-gemini | `gemini-4-hydrogen` | FREE_PLAN | 1M | text, image, video, audio, file | [Model](https://aistudio.google.com/docs/models/gemini-4-hydrogen) / [Pricing](https://aistudio.google.com/docs/pricing) |
| google-gemini | `gemini-3.8-flash` | FREE_PLAN | 1M | text, image, video, audio, pdf | [Model](https://aistudio.google.com/docs/models/gemini-3.8-flash) / [Pricing](https://aistudio.google.com/docs/pricing) |
| google-gemini | `gemini-helium` | FREE_PLAN | Unknown | Unknown | [Model](https://aistudio.google.com/docs/models/gemini-helium) / [Pricing](https://aistudio.google.com/docs/pricing) |
| openrouter | `nvidia/nemotron-3-ultra-550b-a55b:free` | FREE_VARIANTS | 1M | text | [Model](https://openrouter.ai/nvidia/nemotron-3-ultra-550b-a55b:free) / [Pricing](https://openrouter.ai/nvidia/nemotron-3-ultra-550b-a55b:free) |
| openrouter | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | FREE_VARIANTS | 256K | text, image, video, audio | [Model](https://openrouter.ai/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free) / [Pricing](https://openrouter.ai/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free) |
| openrouter | `qwen/qwen3-coder:free` | FREE_VARIANTS | 1M | text | [Model](https://openrouter.ai/qwen/qwen3-coder:free) / [Pricing](https://openrouter.ai/qwen/qwen3-coder:free) |
| zai | `glm-4.7-flash` | FREE_PLAN | 200K | text | [Model](https://docs.z.ai/guides/llm/glm-4.7) / [Pricing](https://docs.z.ai/guides/overview/pricing) |
| zai | `glm-4.6v-flash` | FREE_PLAN | 128K | text, image, video, file | [Model](https://docs.z.ai/guides/vlm/glm-4.6v) / [Pricing](https://docs.z.ai/guides/overview/pricing) |
| cerebras | `inkling-2-small` | TRIAL_CREDITS | 64K | Unknown | [Model](https://inference-docs.cerebras.ai/models/overview) / [Pricing](https://inference-docs.cerebras.ai/console/account-billing) |
| cerebras | `gpt-oss-120b` | TRIAL_CREDITS | 65K | Unknown | [Model](https://inference-docs.cerebras.ai/models/overview) / [Pricing](https://inference-docs.cerebras.ai/console/account-billing) |
| cerebras | `qwen-3.8-27b` | TRIAL_CREDITS | 64K | Unknown | [Model](https://inference-docs.cerebras.ai/models/overview) / [Pricing](https://inference-docs.cerebras.ai/console/account-billing) |
| alibaba | `qwen4-max` | NEW_USER_QUOTA | Unknown | Unknown | [Model](https://www.alibabacloud.com/help/en/model-studio/model-pricing) / [Pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing) |
| alibaba | `qwen3.8-max` | NEW_USER_QUOTA | Unknown | Unknown | [Model](https://www.alibabacloud.com/help/en/model-studio/model-pricing) / [Pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing) |

### Added/updated providers
- **Google Gemini** — Eligible free-tier projects; model-specific limits and regional terms; extra features may cost money. [Official](https://aistudio.google.com/docs/pricing)
- **Z.AI** — Selected Flash models only; other models billed. Quota and eligibility unverified. [Official](https://docs.z.ai/guides/overview/pricing)
- **Cerebras Inference** — One-time $5 trial credit, expires after 30 days; verified payment method required. Not a recurring free plan. [Official](https://inference-docs.cerebras.ai/console/account-billing)
- **Alibaba Cloud Model Studio** — Selected models: 1M initial tokens in Singapore international region, 90 days; paid overage possible. Free Quota Only setting must be independently verified before use. [Official](https://www.alibabacloud.com/help/en/model-studio/model-pricing)

### Evaluation protocol (no scores yet)
- **coding (25%)**: Hidden functional tests, regression fixes, repository edits and test pass rate.
- **architecture (20%)**: Constraint adherence, design trade-offs, security boundaries, maintainability and integration.
- **multimodal (15%)**: Synthetic Persian OCR/document and screenshot QA; modality-specific accuracy, unsupported input marked not applicable.
- **tool_calling (15%)**: Schema validity, correct tool selection, multi-turn results and refusal of unauthorized actions.
- **cost (15%)**: Verify both token prices, extra charges, quota, expiration, region and account; fail closed on unknown charges or paid fallback.
- **privacy (10%)**: Verify applicable terms, retention, training, region and organization approval; no confidential prompts.

Hard gates: Explicit account/quota and cost check; no paid fallback; Provider-specific privacy and terms review; Synthetic or public fixtures only; no secrets; Exact model ID and reproducible receipt; no inference until separately approved.

### New GitHub discovery leads
- https://github.com/mnk-works/opencode-free-providers — community only.
- https://github.com/reqsgjh/free-coding-agent-models — community only.
- https://github.com/ai-gateways/awesome-free-ai-providers — community only.
- https://github.com/6yte96/freebuffet — community only.
- https://github.com/KhairallahA/awesome-free-ai — community only.

Daily watch: metadata-only reconciliation against reviewed exact route IDs, observed capability hints, and missing OpenRouter free variants flagged for manual review. No automatic promotion; no inference or credential access. Scheduled execution is not proven by a fixture test.
