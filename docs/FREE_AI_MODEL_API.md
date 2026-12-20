# Free AI Model & API Atlas

Snapshot: 2026-12-20. **Reference-only; no inference requests or API keys tested.** This is a separate provider/model registry, not a second tool repository inventory. No zero-cost or production-use guarantee.

## Provider watchlist

| Provider | Status | Quota / conditions | Source |
|---|---|---|---|
| NVIDIA NIM | PROTOTYPE_FREE_ENDPOINT | Model-specific trial availability; quota and account eligibility unknown. | [Evidence](https://build.nvidia.com/models) |
| OpenCode Console | PROMOTIONAL_FREE | Rotating free IDs; check input and output pricing and account availability before use. | [Evidence](https://opencode.ai/docs/console/models) |
| OpenRouter | FREE_VARIANTS | 20 RPM and 50 requests/day without credit purchase; only :free variants; limits and provider availability may change. | [Evidence](https://openrouter.ai/collections/free-models) |
| Groq | FREE_PLAN | Model-specific limits; actual account quota must be checked. | [Evidence](https://console.groq.com/docs/rate-limits) |
| Cloudflare Workers AI | FREE_ALLOCATION | 10,000 neurons/day on Workers Free; some frontier models require paid billing; account-scoped endpoint. | [Evidence](https://developers.cloudflare.com/workers-ai/platform/pricing/) |
| ModelScope | COMMUNITY_CANDIDATE | Check official API terms and eligible models. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Google Gemini | COMMUNITY_CANDIDATE | Check official free-tier eligibility, supported models and data use. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Kilo Code | COMMUNITY_CANDIDATE | Check gateway terms, API availability and model pricing. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| LLM7.io | COMMUNITY_CANDIDATE | Check terms, key requirements and provider provenance. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Mistral AI | COMMUNITY_CANDIDATE | Credits and metered billing may apply. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Cohere | COMMUNITY_CANDIDATE | Check trial key restrictions and endpoint compatibility. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| OVHcloud AI Endpoints | COMMUNITY_CANDIDATE | Confirm any anonymous or free allocation. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Agnes AI | COMMUNITY_CANDIDATE | Check official API and pricing. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Aion Labs | COMMUNITY_CANDIDATE | Native REST; OpenCode compatibility unverified. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Gonka Broker | COMMUNITY_CANDIDATE | Check pricing, terms, and endpoint ownership. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Z.AI | COMMUNITY_CANDIDATE | Check regional and model-specific free eligibility. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Chutes.ai | COMMUNITY_CANDIDATE | Check current free vs paid plan. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| GLHF | COMMUNITY_CANDIDATE | Check current availability and quota. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| xAI | COMMUNITY_CANDIDATE | Credits claimed by community; no free entitlement confirmed. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| SiliconFlow | COMMUNITY_CANDIDATE | Check free models and region. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Ollama Cloud | COMMUNITY_CANDIDATE | Check cloud free quota separately from local Ollama. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Perch AI | NOT_PUBLIC_API_REPORTED | Excluded from API shortlist: community reports chat workbench only. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |
| Cline | NOT_PUBLIC_API_REPORTED | Excluded: community reports free promotional models are IDE/CLI only. | [Evidence](https://github.com/open-free-llm-api/awesome-freellm-apis/blob/main/status.json) |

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
