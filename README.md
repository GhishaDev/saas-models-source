# SaaS Models Source

> **No longer updated (since 2026-12-23).** `filtered_models.json` is frozen: new models, price changes and retirements after that date are not in it, so do not use it for current prices. The catalogue is now maintained in a private service; if you have access to that service, read from there instead. The file and the rules in this repo are kept as history.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

A comprehensive tool for filtering and syncing AI model data from LiteLLM, designed for SaaS applications that need up-to-date model information.

## Features

- **Multi-Provider Support**: Filters models from OpenAI, Anthropic, Google, Z.AI (GLM international), Bigmodel (智谱开放平台, GLM domestic), DeepSeek, Moonshot (Kimi), DashScope (阿里云百炼 / Alibaba Cloud Model Studio — Qwen), Volcengine (ByteDance Ark domestic — Doubao Seedance video), BytePlus (ByteDance Ark overseas — Dreamina Seedance video), TypeSafe (Jev decision models), ArticuLM (self-hosted models), and two aggregator mirrors: new-api and ecloud_aicc
- **Multi-Modal Support**: Chat (language), embedding, image generation, video generation, and audio (speech / transcription) models
- **Smart Filtering Rules**: Comprehensive exclusion rules for deprecated, preview, and versioned models
- **Mode-Aware Price Validation**: Validates pricing using mode-specific fields (per-token, per-image-token, per-image)
- **Flexible Output**: JSON export ready for database synchronization
- **Detailed Statistics**: Track filtering metrics and exclusion reasons with full consistency between `stats.passed` and exported count

## Supported Providers

- **OpenAI**: GPT-6 series (6.3 Astra, 6.2 Astra, 6.2 Astra for Law, 6.2 Sol, Astra, Astra for Law, 6.1 Sol, 6.1 Terra, Sol, Luna, Cyber — `gpt-6-cyber` needs Daybreak Red access), the healthcare configurations (`gpt-6.3-astra-healthcare`, `gpt-6.2-astra-healthcare`, `gpt-6.2-sol-healthcare`, `gpt-6-astra-healthcare`, `gpt-6.1-sol-healthcare`, `gpt-6.1-terra-healthcare`, `gpt-6-luna-healthcare`, Responses API only), GPT-Rosalind (`gpt-6-rosalind`, `gpt-rosalind-discovery`, `gpt-rosalind-research` — life sciences, trusted-access only), GPT-5 series (the `gpt-5*-chat-latest` variants are **all shut down** and excluded), `chat-latest` (the current ChatGPT model), `o3` (`o3-mini` / `o4-mini` shut down 2026-10-23 and excluded), text-embedding models, `gpt-image-*` series (`gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`, `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare`, `gpt-image-2`; `gpt-image-1` shut down 2026-10-23, `gpt-image-1.5` and `gpt-image-1-mini` 2026-12-01, all excluded), plus a curated audio / realtime allow-list covering the current generation (`gpt-live-1.1`, `gpt-live-1`, `gpt-realtime-2.1`, `gpt-realtime-2.1-mini`, `gpt-realtime-translate`, `gpt-live-transcribe`, `gpt-realtime-whisper`, `gpt-transcribe`, `gpt-4o-transcribe`, `gpt-4o-mini-transcribe`) and the still-live older SKUs (`gpt-4o`, `gpt-4o-mini`, `gpt-realtime`, `gpt-4o-realtime-preview-2024-12-17`, `gpt-4o-mini-tts`, `tts-1`, `tts-1-hd`, `whisper-1`)
- **Anthropic**: Claude 4.5+ series (Haiku, Sonnet, Opus), the Claude 5 flagships (Opus 5.5, Opus 5, Sonnet 5.5, Sonnet 5, Haiku 5.5) and the Fable / Mythos 5.1 pair, including dated snapshots
- **Google**: Gemini 2.5+ series (Flash, Flash-Lite, Pro) through **Gemini 3.8 Flash**, **Gemini 4 Argon**, **Gemini 4 Carbon**, **Gemini 4 Hydrogen** and **Gemini 4 Neon**, Gemini Embedding 2, and the `gemini-*-image*` series. Models Google has **shut down** are excluded by exact key — the pipeline reads no lifecycle signal, so [the deprecations page](https://ai.google.dev/gemini-api/docs/deprecations) must be checked by hand on every sweep — including the Nano Banana line: **Nano Banana 2** = `gemini-3.1-flash-image`, **Nano Banana 2 Lite** = `gemini-3.1-flash-lite-image`, **Nano Banana Pro** = `gemini-3-pro-image`, **Nano Banana 2.1** = `gemini-nano-banana-2.1`
- **Z.AI (GLM, international)**: Whitelist-curated `zai/glm-*` SKUs with z.ai-authoritative data overlay (GLM-4.5/4.6/4.7/5/5.1/5.2/5.3 family, plus GLM-5.4 pre-staged ahead of release at GLM-5.3's price, including the natively-multimodal GLM-5.3-Flash, GLM-5.3-FlashX and its legal-domain variant GLM-5.3-FlashX-Legal, + vision/OCR variants), priced in USD. Also **GLM-ASR-2512** (`zai/glm-asr-2512`, speech recognition, $3.00 / M input tokens, output free) and the text embeddings **Embedding-3** / **Embedding-2** (`zai/embedding-*`, $7.14e-08 / M-token rate from bigmodel.cn's ¥0.5; z.ai itself publishes no embedding API or price)
- **Bigmodel (智谱开放平台, GLM domestic gateway)**: Whitelist-curated `bigmodel/glm-*` SKUs that mirror sibling `zai/*` USD pricing 1:1 (17 SKUs: GLM-5.4, GLM-5.3-FlashX, GLM-5.3-FlashX-Legal, GLM-5.3-Flash, GLM-5.3, GLM-5.2, GLM-5.1, GLM-5, GLM-5-Turbo, GLM-5V-Turbo, GLM-4.7, GLM-4.7-FlashX, GLM-4.6V, GLM-4.6V-FlashX, GLM-4.5-Air, GLM-4.5V, GLM-OCR), plus **GLM-ASR-2512** (`bigmodel/glm-asr-2512`, speech recognition), whose price is mirrored from `zai/` the same way, and the text embeddings **Embedding-3** and **Embedding-2** (`bigmodel/embedding-*`), mirrored from `zai/embedding-*` too
- **DeepSeek**: Whitelist-curated active SKUs from `api-docs.deepseek.com/quick_start/pricing` — the two models the page lists, plus one legacy alias: `deepseek-flash` (DeepSeek-V4.1-Flash, model version V4.1-Flash-1017 as of 2026-11-12, **$0.30 / $1.20**, cache $0.006, vision), `deepseek-v4-flash` and `deepseek-v4.1-flash` (**aliases** of the same model, identical price) and `deepseek-v4-pro` (**$1.32 / $3.96**, cache $0.044, no vision). All 1M context / 393,216 max output. The official tariff is **USD-native** and split into peak / off-peak windows: the flat fields carry the **peak** rate, and `off_peak_pricing` (from upstream since v1.16.44) carries the half-price rates with their UTC windows
- **Moonshot (Kimi)**: Whitelist-curated SKUs from `platform.kimi.ai/docs/pricing/chat` (6 SKUs). **K3 series** (1M context, cache writes billed per TTL): Kimi K3.1 Pro — $2 / $10 per M, cache-hit $0.20, writes $2 (5m) / $4 (1h); Kimi K3.1 Pro HighSpeed — $4 / $20, cache-hit $0.20, writes $4 / $8; Kimi K3 — $3 / $15, cache-hit $0.30, writes $3 / $6. **K2 series** (256K, retiring end of December 2026): Kimi K2.7 Code — $0.95 / $4.00, cache-hit $0.19; Kimi K2.7 Code HighSpeed — $1.90 / $8.00, cache-hit $0.38; Kimi K2.6 — $0.95 / $4.00, cache-hit $0.16. K3 and K2.7 Code come from upstream with small overlays. K3.1 Pro, K3.1 Pro HighSpeed and K2.7 Code HighSpeed are pre-staged via `MOONSHOT_SYNTH_DATA`, and each HighSpeed variant takes its capability flags from its base model through `CAPABILITY_MIRRORS`. K2.6 comes straight from upstream
- **DashScope (阿里云百炼 / Alibaba Cloud Model Studio, Qwen)**: Whitelist-curated `dashscope/*` SKUs (6 SKUs — the Qwen **3.8** and **3.7** generations, all ~1M context). Prices are the **effective (post-discount)** ones from [qwencloud.com/pricing/api](https://www.qwencloud.com/pricing/api); `qwen3.7-plus` / `qwen3.7-flash` are **tiered by request input size**. *DashScope* is the API/SDK identifier (`dashscope.aliyuncs.com`, `DASHSCOPE_API_KEY`) for the service branded 百炼 / Model Studio — LiteLLM names the provider after the technical id, and using the same namespace means an upstream key of the same name merges instead of colliding. **Unrelated to ModelScope (魔搭)**, which is Alibaba's open-weights community hub. Prices are the **International USD** tariff (the domestic 百炼 CNY book is separate and deliberately not mixed in)
- **Volcengine (ByteDance Ark — Doubao Seedance video + Seedream image)**: **10 Seedream image** SKUs (5.5 / 5.0 Pro / 5.0 Flash / 4.0, with their dated stamps; 5.0, 5.0 Lite and 4.5 retired after their 2026-11-24 EOS) billed **per image** in CNY → USD at the 7.0 policy rate. Field names follow the per-image Seedream cost calculator that reads them downstream, because that reader defines their meaning. Plus whitelist-curated Seedance 2.0 + 2.5 video SKUs from [volcengine.com/docs/82379/1544106](https://www.volcengine.com/docs/82379/1544106) (10 entries: 2.0 standard / Fast / Mini × {dated + alias}, plus Seedance 2.5 {dated `-260628` + alias} — 480P/720P 70 / 42 CNY/M no-video / with-video, 1080P 77 / 46 CNY/M, 4K 31 / 19 CNY/M (official since 2026-11-16) — plus Seedance 2.5 Flash {dated `-261115` + alias}, 480P/720P 46 / 28 CNY/M). Prices stored as **USD/token** via the standard `output_cost_per_token[_<res>][_with_input_video]` family — the underlying CNY tariff has been converted at a fixed policy FX rate (`1 USD = 7.0 CNY`), so billing happens in USD with no runtime FX lookup
- **BytePlus (ByteDance Ark overseas, Dreamina Seedance video + Seedream image)**: Whitelist-curated Seedream image SKUs (Dola Seedream 5.5 / 5.0 Pro / Flash, Seedream 5.0 Lite / 4.5 / 4.0, × {dated + alias}, USD per image; see the BytePlus section) and Dreamina Seedance 2.0 + 2.5 video SKUs from [docs.byteplus.com/en/docs/ModelArk/1544106](https://docs.byteplus.com/en/docs/ModelArk/1544106) (10 entries: 2.0 standard / Fast / Mini + 2.5 + 2.5 Flash, each × {dated + alias}). BytePlus is the overseas sibling of Volcengine — same Ark platform, same YYMMDD version stamps — but a different brand and a **USD-native tariff**, so these are independent SKUs, *not* mirrors of `volcengine/*`. List prices in USD/M tokens (no-video / with-video): 2.5 — 480P/720P **10.70 / 6.40**, 1080P **11.70 / 7.00**, 4K **4.70 / 2.90** (official since 2026-11-16); 2.0 — 480P/720P **7.00 / 4.30**, 1080P **7.70 / 4.70**, 4K **4.00 / 2.40**; 2.0 Fast — **5.60 / 3.30**; 2.0 Mini — **3.50 / 2.10**; 2.5 Flash — **7.00 / 4.30**. Same `output_cost_per_token[_<res>][_with_input_video]` field family as Volcengine, but **no FX conversion is applied**
- **new-api (aggregator gateway)**: Reverse-whitelist mirror provider. Every `new-api/<sku>` is a full copy of an already-populated `<vendor>/<sku>` record with only `litellm_provider` re-labelled. Seedance is the first family mirrored (9 SKUs from `volcengine/doubao-seedance-*`); extending to more vendors is a two-line change (whitelist entry + `NEWAPI_MIRROR_SOURCES` mapping)
- **ecloud_aicc (aggregator gateway)**: Second mirror provider — same mechanic as new-api, distinct namespace so deployments routing through the ecloud_aicc gateway can address SKUs by their aggregator-side name. Currently mirrors the same 9 Seedance SKUs from `volcengine/doubao-seedance-*`
- **TypeSafe (decision models)**: `typesafe/jev-1.14.0` (newest), `typesafe/jev-1.13.0` and the documented aliases `jev-latest` / `jev-preview` (both → 1.14.0), reverse-whitelisted by `TYPESAFE_ALLOWED_KEYS`. Jev returns typed answers (a probability, a choice or a score), not text; $0.042 per M input tokens, output free ([docs.typesafe.ai/models](https://docs.typesafe.ai/models)). Text and image input (`supports_vision`, since v1.16.66). Exported as type **`decision`**.
- **Decision 3.0 under `typesafe/` (decision models, not TypeSafe's)**: `typesafe/articulm-d3-mini` and `typesafe/articulm-d3-flash`, the open-weight [d3-mini](https://huggingface.co/vllm-sr/d3-mini) (4.54B) and [d3-flash](https://huggingface.co/vllm-sr/d3-flash) (8.39B) decision models of the vLLM Semantic Router project (Apache-2.0), self-hosted behind a System One endpoint. Listed under `typesafe/` only because that is the provider a proxy routes `/v1/systemone` upstreams through; the `articulm-` prefix keeps them apart from Jev. No vendor price page exists, so prices are set by policy against Jev's tariff: d3-flash $0.042 and d3-mini $0.021 per M input tokens, output free. Text, images and video in; input limit 32,768 tokens (the longest input the model cards document). Exported as type **`decision`** (`ARTICULM_D3_SYNTH_DATA`).
- **ArticuLM (self-hosted models)**: models the catalogue's operators deploy themselves, classified by **host**, not by brand. The key prefix `articulm/` sets the top-level `provider: articulm` (`PROVIDER_BY_KEY_PREFIX`); `raw_data.litellm_provider` keeps the real gateway route, which is also emitted as top-level `protocol`. Prices are policy sale prices. Today: **`articulm/articulm-minimax-h3`** (MiniMax H3 video, `protocol: volcengine`, `model_family: minimax`), **$1.00 per M output tokens**. This is a policy sale price anchored to the [MiniMax pricing page](https://platform.minimax.io/docs/guides/pricing), which lists MiniMax-H3 768P at $0.08 per second: a 720p second costs the same here. 480p is billed at the same per-token rate; MiniMax lists no 480P tier for the standard model. Input video and images are not billed separately; 2K is not offered.

## Supported Model Types

| Type | Mode | Examples |
|------|------|----------|
| `language` | `chat` | `claude-opus-4-7`, `gpt-5.5`, `gemini/gemini-3-pro-preview`, `zai/glm-5`, `bigmodel/glm-5`, `deepseek/deepseek-v4-flash`, `dashscope/qwen3.8-flash` |
| `embedding` | `embedding` | `text-embedding-3-large`, `gemini/gemini-embedding-2`, `zai/embedding-3`, `bigmodel/embedding-3` |
| `image` | `image_generation` | `gpt-image-2`, `gemini/gemini-2.5-flash-image` |
| `video` | `video_generation` | `volcengine/doubao-seedance-2-0`, `byteplus/dreamina-seedance-2-5`, `new-api/doubao-seedance-2-0-fast`, `ecloud_aicc/doubao-seedance-2-0-mini` |
| `audio` | `audio_speech`, `audio_transcription` | `gpt-4o-mini-tts` / `tts-1` / `tts-1-hd` (TTS), `gpt-4o-mini-transcribe` / `whisper-1` / `zai/glm-asr-2512` / `bigmodel/glm-asr-2512` (ASR) |
| `decision` | `evaluation` | `typesafe/jev-1.14.0`, `typesafe/jev-1.13.0`, `typesafe/jev-latest`, `typesafe/jev-preview`, `typesafe/articulm-d3-mini`, `typesafe/articulm-d3-flash`, `gemini/gemini-decision-1`, `dashscope/decision-model` |

**Decisions routes.** `gpt-6-luna` stays type `language` because it is also a chat model; its Decisions capability shows up as `/v1/decisions` and `/v1/systemone` in `supported_endpoints`. The two routes are two request formats for the same kind of call (`input` = OpenAI, `state` = System One), so every decision model is listed on both, whichever one its vendor hosts. `GATEWAY_ENDPOINTS` adds them to upstream's list instead of replacing it.

## Price and Lifecycle Calendar

Dates that need a human to look at something. **Nothing in the pipeline reads a
lifecycle or expiry signal** — `should_exclude_with_reason` never looks at
`deprecation_date`, and no overlay knows what day it is. These are manual checks.

Two rules learned the hard way:

- **Verify before acting on a scheduled date.** A calendar entry is a reminder to
  *check*, not an instruction to change. On 2026-09-01 a scheduled `claude-sonnet-5`
  revert would have been wrong — Anthropic had cancelled the increase (v1.16.20).
- **Read the markup, not the number.** A lapsed promotion and a price rise look
  identical in rendered text. Vendors mark discounts structurally: qwencloud uses
  `originalPrice` / `discountedPrice` / `discountTag` spans, docs.z.ai uses a price
  *pair*. Check the cell structure (v1.16.24, v1.16.29).

### ⏳ Time-boxed prices

| Date | What | Direction | Action |
|---|---|---|---|
| **2026-12-31** | `gpt-6-astra-law` promotional pricing, *"available at least through December 31, 2026"* ($10 / $1 cached / $50; >272K $20 / $2 / $75) | Price will probably **rise** → we would **under**-bill | Re-check. Same shape as `gpt-5.6-sol`: no post-promo price is published. |
| **2026-12-31** | `gpt-6.2-astra-law` promotional pricing (the "Legal model configurations" row), *"at least through December 31, 2026"* ($8 / $0.40 cached / $40; >272K $16 / $0.80 / $60) | Price will probably **rise** → we would **under**-bill | Re-check together with `gpt-6-astra-law`. No post-promo price is published. |
| **2026-12-31** | Healthcare configurations promotional pricing, *"available at least through December 31, 2026"* (`gpt-6.3-astra-healthcare` and `gpt-6.2-astra-healthcare` $8 / $0.40 / $40, `gpt-6.2-sol-healthcare` $2 / $0.10 / $10, `gpt-6-astra-healthcare` $10 / $1 / $50, `gpt-6.1-sol-healthcare` $2 / $0.10 / $10, `gpt-6.1-terra-healthcare` $1 / $0.05 / $5, `gpt-6-luna-healthcare` $0.10 / $0.01 / $0.50; >272K tiers too) | Price will probably **rise** → we would **under**-bill | Re-check together with the Astra for Law and Rosalind rows. No post-promo price is published. |
| **2026-12-31** | `gpt-6-rosalind` promotional pricing, *"at least through December 31, 2026"* ($10 / $1 cached / $50; long context $20 / $2 / $75) | Price will probably **rise** → we would **under**-bill | Re-check together with the two Astra for Law rows. No post-promo price is published. |
| **2027-01-01** | `gemini-3.6-flash`, `gemini-3.7-flash`, `gemini-3.8-flash`: *"$0.75 through December 31, 2026. $1.50 starting January 1, 2027"* (output $3.75 → $7.50, cache $0.075 → $0.15) | Price will **rise** | Re-check **upstream**, which tracks the effective rate. Do **not** pre-load the future price — that is what made `gemini-3.6-flash` over-bill 2× (v1.16.30). |
| **2027-03-01** | `gpt-6.2-astra`, `gpt-6.2-sol` Ultrafast: 3× Standard *"through February 28, 2027"*, 6× from March 1, 2027 (6.2 Astra $24 → $48 in, $120 → $240 out; 6.2 Sol $6 → $12, $30 → $60) | Price will **rise** → we would **under**-bill | Both come from `PRESTAGED`. If the pin has not brought them in by then, update the `*_ultrafast` fields to 6×; otherwise re-check upstream. |

**Recurring — DeepSeek on Chinese public holidays.** DeepSeek bills the whole day off-peak
(half price); `off_peak_pricing` has no holiday calendar, so weekday peak windows on a holiday
are billed at the peak rate. Over-billing, never under-billing. Next: **2027-01-01** (New
Year's Day), then the 2027 Spring Festival. Nothing to change in the catalogue; reconcile
holiday invoices if it matters. (First occurrence was National Day, 2026-10-01 → 10-07.)

**No published end date** — recorded inline in the code instead, so restoring list price is a copy-paste:

- `dashscope/qwen3.7-plus` — 20% off in both input-size tiers.
- z.ai / bigmodel GLM family — *"Limited-time Free"* cache **storage**. Only storage;
  cache-*hit* rates are normal and are what the catalogue stores.

### 🔴 Vendor-confirmed shutdowns

OpenAI is explicit: its tables say **"Shutdown date"** and the page defines it as
*"the model or endpoint will no longer be accessible."* Anthropic marks a model
**`Deprecated`** with a retirement date once it is actually going. These are real.

| Date | Models we still carry | Replacement |
|---|---|---|
| **2026-12-11** | `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `o3` | `gpt-6.1-sol` / `gpt-6.1-terra` / `gpt-6-luna` / `gpt-6.1-sol` (per OpenAI) |
| **End of Dec 2026** (no exact date) | Kimi K2 series: `moonshot/kimi-k2.7-code`, `kimi-k2.7-code-highspeed`, `kimi-k2.6`. Kimi: *"starting October 31, 2026, K2 series models will no longer be available to newly registered users … We plan to retire all K2 series models by the end of December 2026"*. New Kimi accounts we register after 10-31 cannot call them | `kimi-k3.1-pro` (Kimi's migration link) |
| **2027-01-06** | `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts` | `gpt-realtime-2.1-mini` (per OpenAI) |
| **2027-01-14** | `gpt-4.1`, `gpt-4.1-mini`, `gpt-4o`, `gpt-4o-mini` | `gpt-6-luna` |
| **2027-01-20** | `gpt-realtime` | `gpt-realtime-2.1` |
| **2027-02-10** | `gpt-image-2` (notice 2026-11-10) | `gpt-image-2.6-sunburst` / `gpt-image-2.6-flare` |
| **2027-02-26** | `whisper-1`, `gpt-4o-transcribe`, `gpt-4o-mini-transcribe` | `gpt-transcribe` / `gpt-live-transcribe` |
| **2027-04-01** | `gpt-5.1`, `gpt-5.3-codex`, `gpt-5.4-nano` | `gpt-6-sol` / `gpt-6-sol` / `gpt-6-luna` |

### ⚪ Availability floors — NOT shutdowns

Anthropic and Google publish a *lower bound* on how long a model will stay up. These
read like shutdown dates and are not.

- **Anthropic** lists every other model we carry as **`Active`**, with *"Not sooner than
  &lt;date&gt;"*. Nearest floors: `claude-haiku-4-5-20251001` 2026-10-15,
  `claude-opus-4-5-20251101` 2026-11-24 — Active, not deprecated. A floor can turn into
  a real shutdown: `claude-sonnet-4-5`'s floor was 2026-09-29, and on 2026-09-30 it was
  marked Deprecated with a 2026-11-30 retirement; it is now retired and excluded (v1.16.86). v1.16.32
  wrongly reported floors as shutdowns; see v1.16.40.
- **Google** states the same: *"the shutdown dates listed in the table indicate the
  **earliest possible** dates on which a model might be retired."* Current entries:
  `gemini/gemini-2.5-flash-image` **2027-03-15** (moved from 2026-10-02; replacement now
  `gemini-3.1-flash-lite-image`) and `gemini/gemini-3.1-flash-lite` 2027-05-07.
  `gemini/gemini-3.1-flash-image` is **deprecated with no shutdown date** — "Migrate to
  gemini-nano-banana-2.1" (changelog, 2026-10-06). Upstream invented a 2026-10-29 date for
  it; `GOOGLE_SYNTH_DATA` overrides that back to none.
  ⚠️ Google's "Recommended replacement" column has named a model that was **itself
  already shut down** (`gemini-3.1-flash-image-preview`, retired 2026-06-25) and Google
  rewrites both dates and replacements over time. Re-read it rather than trusting a past
  entry here.

### Where to check

| Provider | Page |
|---|---|
| OpenAI | [developers.openai.com/api/docs/deprecations](https://developers.openai.com/api/docs/deprecations) |
| Anthropic | [platform.claude.com/docs/en/about-claude/model-deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations) |
| Google | [ai.google.dev/gemini-api/docs/deprecations](https://ai.google.dev/gemini-api/docs/deprecations) |
| Others | No deprecation feed; reverse-whitelists hold back retired SKUs (Moonshot, DeepSeek, Z.AI, DashScope) |

Upstream's `deprecation_date` covers only some models and its meaning varies by
vendor, so scanning it is a cheap first pass, **not** a substitute for these pages.

## Capability flags

`supports_*` flags are held to the same standard as prices, not treated as pass-through
baggage. Precisely what has been verified, as of v1.16.44–45:

- every flag that **changed** in the 2026-09-30 upstream sync, and every flag on a
  **pre-staged** entry, was checked against the vendor's own docs;
- flags upstream and the export **already agreed on** at that baseline were not all
  individually re-verified. Agreement is not correctness — v1.16.45 found two stale
  `true`s on `gemini-2.5-flash-image` that were wrong on *both* sides, invisible to any diff.
  Verify on the vendor page whenever you touch a model; a sync only surfaces what changed.

### Who reads them, and why a stale `true` is dangerous

Downstream consumers forward catalogue capability flags into LiteLLM deployments
(`model_info.supports_*`). It forwards **only flags whose value is `true`**; false and
absent flags are omitted. LiteLLM gates request parameters on those flags, and an
explicit flag on a deployment is authoritative. For example, it strips `thinking` /
`output_config.effort` from Claude requests unless `supports_adaptive_thinking` /
`supports_output_config` are set, and accepts `reasoning_effort: minimal | none | xhigh |
max` only when the matching `supports_*_reasoning_effort` flag is `true`. So:

| Flag state here | What happens downstream | Risk |
|---|---|---|
| **stale `true`** — the vendor does not support it | LiteLLM passes the parameter through; the vendor rejects it | **live 400** — highest |
| **missing `true`** — the vendor supports it | the flag is never forwarded; the feature is silently disabled | silent degradation |
| wrong `false` | not forwarded, but other readers use it | still must be correct |

### The policy

1. **Vendor-verified.** A flag's value comes from the vendor's own model page, API
   reference or feature guide — never from upstream alone. Upstream is usually right,
   and where it is, its value simply flows through; where it is not, the vendor wins.
2. **Absent when undocumented.** If the vendor does not document a capability, the flag
   is left out. `false` is never written as a placeholder. Mapping a vendor's feature name
   onto a LiteLLM flag counts as documented (z.ai's "Context Caching" →
   `supports_prompt_caching`), and the mapping is written down next to the data.
3. **Overrides are allowlisted.** A synth entry for a key upstream already carries may set
   a `supports_*` flag only to deliberately differ from upstream, and every such pair must
   be listed in `ModelSyncRules.CAPABILITY_OVERRIDES` with the vendor URL and date that
   justify it. `capability_check.py` fails if a synth flag:
   - **equals** upstream (`redundant` — changes nothing today, pins stale state tomorrow);
   - **differs** from upstream, including upstream not defining it, without an allowlist
     entry (`unlisted-override`);
   - or if an allowlist entry is no longer used (`orphan-override`).
4. **Pre-staged entries may carry flags.** A key absent upstream has no other source, so
   its synth entry is authoritative. Once upstream carries the key, the entry is reduced to
   its documented overrides — the same rule the repo has long applied to prices.
5. **Derived, not duplicated.** `CAPABILITY_MIRRORS` copies every `supports_*` from a
   source to a target that the vendor says is the same model: all `bigmodel/*` from their
   `zai/*` sibling, and `moonshot/kimi-k2.7-code-highspeed` from `kimi-k2.7-code`
   (*"the same model as Kimi K2.7 Code"*), and five Anthropic alias / dated-snapshot pairs
   (an alias *is* its snapshot). Targets hand-write no flags; a test enforces it, and a
   second test fails any exported Claude alias whose flags differ from its dated snapshot.

## Installation

```bash
git clone https://github.com/your-org/saas-models-source.git
cd saas-models-source
```

## Usage

### Basic Usage

```bash
python filter_models.py
```

This will:
1. Fetch the latest model data from LiteLLM
2. Apply filtering rules
3. Save filtered models to `filtered_models.json`

### Advanced Options

```bash
# Show summary only, don't save file
python filter_models.py --stats-only

# Quiet mode (summary only)
python filter_models.py --quiet

# Filter to specific provider
python filter_models.py --provider openai

# Custom output file
python filter_models.py --output my_models.json

# Custom upstream source — a URL or a local file (default: the pinned snapshot)
python filter_models.py --url https://custom-source.com/models.json
python filter_models.py --url ./upstream_pinned.json
```

## Checks, CI and the drift report

```bash
pip install -r requirements-dev.txt
pytest -q                                   # offline unit tests

python capability_check.py                  # capability-overlay policy (pinned snapshot)

python drift_report.py --pinned             # committed export vs regeneration at the pin
                                            #   — should say "No drift."
python drift_report.py                      # vs LIVE upstream: what a sync would bring
python drift_report.py --pinned --fail-on stale-true   # CI form; --fail-on any = strict
python drift_report.py --output report.md   # also write the Markdown report
```

The drift report groups every field-level difference into **stale-true**, **missing-true**,
**changed-false**, **price-changed** (includes removals), **price-added** and
**other-changed** (every remaining `raw_data` field, plus the export's own top-level fields
as `top:<field>`), plus models added or removed. It never writes to `filtered_models.json`.

"Price" means anything that changes what a request is billed — every `*cost*` field and
also `tiered_pricing`, `off_peak_pricing`, `provider_specific_entry` and `*_multiplier`,
which carry no "cost" in their name. **Limit:** the report diffs the export against a
regeneration, so a value that is wrong on both sides shows no drift. It detects change; it
is not a vendor audit.

**CI** (`.github/workflows/catalogue-checks.yml`):

- **On every PR** — unit tests; `capability_check.py`; regeneration with
  `python filter_models.py -o /tmp/regenerated.json` against the pinned snapshot; no
  stale-true drift; and the regenerated export must reproduce the committed file exactly —
  every `raw_data` field and every top-level field, not just prices and capabilities.
  That last check catches any hand edit the rules would not produce — including the
  append-only edits that left entries frozen before v1.16.44. Everything runs against
  the **pin**, so upstream moving overnight can never fail an unrelated PR.
- **Daily** — a drift report against live upstream, published to the run summary and
  uploaded as an artifact. Report-only: drift never fails it, and it never applies anything
  (a failed fetch of live upstream does fail the run, which is the signal you want).

**Syncing upstream** is a deliberate, reviewed change:

1. Set `ModelSyncRules.UPSTREAM_PIN` to the new `BerriAI/litellm` commit SHA.
2. `python drift_report.py --pinned` and review every capability and price change
   against vendor docs. Where the vendor contradicts upstream, add a synth overlay (and a
   `CAPABILITY_OVERRIDES` entry for `supports_*`); where upstream caught up with an
   overlay, delete it — `capability_check.py` reports those as `redundant`.
3. `python filter_models.py` to regenerate, then commit rules, pin and export together.

## Filtering Rules

### Provider-Specific Rules

#### OpenAI
- ✅ Include: GPT-5 series, o3/o4 series, text-embedding-3-*, `gpt-image-*` series (through the **GPT Image 2.5** pair — see below)
- ✅ Include (audio / realtime allow-list, exact match via `INCLUDE_PATTERNS`). Scope is the **"Realtime and audio generation models"** and **"Transcription models"** tables of [developers.openai.com/api/docs/pricing](https://developers.openai.com/api/docs/pricing) (snapshot 2026-09-04), plus older SKUs that have left the pricing page but still have live model pages:

  | Key | Kind | Rate | Status |
  |---|---|---|---|
  | `gpt-realtime-2.1` | realtime | audio $32 / $0.40 / $64 · text $4 / $0.40 / $24 · image $5 / $0.50 | current |
  | `gpt-realtime-2.1-mini` | realtime | audio $10 / $0.30 / $20 · text $0.60 / $0.06 / $2.40 · image $0.80 / $0.08 | current |
  | `gpt-realtime-translate` | realtime | $0.034 / minute | current |
  | `gpt-live-transcribe` | ASR | $0.017 / minute | current |
  | `gpt-realtime-whisper` | ASR | $0.017 / minute | current |
  | `gpt-transcribe` | ASR | $0.0045 / minute | current |
  | `gpt-4o-transcribe` | ASR | $2.50 / $10.00 · $0.006 / minute | current |
  | `gpt-4o-mini-transcribe` | ASR | $1.25 / $5.00 · $0.003 / minute | current |
  | `gpt-realtime` | realtime | — | off the pricing page, model page live |
  | `gpt-4o-realtime-preview-2024-12-17` | realtime | — | off the pricing page, model page live |
  | `gpt-4o-mini-tts`, `tts-1`, `tts-1-hd`, `whisper-1` | TTS / ASR | — | off the pricing page, model pages live |

  Plus `gpt-4o` and `gpt-4o-mini` themselves. ❌ **Not** included: `gpt-realtime-2`, `gpt-realtime-1.5`, `gpt-realtime-mini` — superseded by 2.1 (the pricing page lists 2 and 1.5 again as of 2026-11-06; keeping them out is a decision, and `-mini` shuts down 2027-01-20), `gpt-audio-1.5` (same decision), and `gpt-4o-transcribe-diarize` (by decision; it is now priced on the Transcription table and shuts down 2027-02-26)
- ✅ Supports **audio_speech** (TTS) and **audio_transcription** (ASR) modes — `PRICE_FIELDS_BY_MODE` accepts per-token, per-second, or per-character billing (whisper-1 uses `input_cost_per_second`; gpt-4o-*-transcribe/tts use `input_cost_per_token` + `output_cost_per_audio_token`; `tts-1` / `tts-1-hd` use `output_cost_per_character`). Standalone `tts-1` / `tts-1-hd` render as their lowercase id, per OpenAI's utility-model style
- ✅ **GPT Image 2.5 is a pair, not a single SKU.** There is no bare `gpt-image-2.5`; OpenAI ships the generation as `gpt-image-2.5-sunburst` (most capable, for editing precision) and `gpt-image-2.5-flare` (fastest, everyday generation), and the official model index lists only those two. Both are **pre-staged in `OPENAI_SYNTH_DATA`** — upstream carries no `gpt-image-2.5*` key at all. Identical tariff, which [developers.openai.com](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst) states outright (*"Token rates match GPT Image 2"*): text **$5 / $1.25 cached**, image **$8 in / $2 cached / $30 out**, text output not billed. Their dated default snapshots (`-2026-09-08`) are excluded by the usual `date_pattern` rule
- ✅ **Two cache rates per SKU, two fields.** Every OpenAI image model publishes a *text* cached-input rate and a *separate, higher* **image** cached-input rate. `cache_read_input_token_cost` holds the text rate (matching upstream); **`cache_read_input_image_token_cost`** — a project-invented key with no upstream counterpart — holds the image rate. Added in v1.16.28 across all six `gpt-image-*` SKUs; before that the image rate was silently billed at the text rate, 20–50% light. ⚠️ Recording the rate is not the same as billing it: downstream billing has to read the field before the shortfall actually closes
- ✅ Include GPT-4.1 lineage: `gpt-4.1`, `gpt-4.1-mini`, `gpt-4.1-nano` (passes narrowed `^gpt-4` pattern)
- ✅ Supports `responses` mode (OpenAI's `/v1/responses` endpoint — used by codex, gpt-*-pro, deep-research families). `MODE_MAPPING["responses"] = "language"`. Only `gpt-5.3-codex` is whitelisted; wider codex / pro / deep-research variants stay excluded (see below)
- ✅ Supports `realtime` mode (OpenAI's `/v1/realtime` endpoint). LiteLLM re-classified these SKUs out of `chat` in 2026-08; `MODE_MAPPING["realtime"] = "language"` keeps them where downstream already had them. `PRICE_FIELDS_BY_MODE["realtime"]` accepts any of the four token billing axes (text in/out, audio in/out), plus `input_cost_per_image` and **`input_cost_per_second`** — the latter because `gpt-realtime-translate` is quoted purely per minute and carries no token price at all, so without it the model reads as unpriced and is dropped. Only allow-listed keys pass; the wider `gpt-realtime-*` family stays excluded via `EXCLUDE_PATTERNS`
- ❌ Exclude: GPT-4 legacy (`gpt-4`, `gpt-4-turbo`, `gpt-4-32k`, `gpt-4-YYYY-MM-DD`) — narrowed pattern preserves GPT-4o and 4.1 families
- ❌ Exclude: o1 series, ada embedding models
- ❌ Exclude: `dall-e-*`, `chatgpt-image-*` (legacy image models)
- ❌ Exclude via `EXCLUDE_MODEL_KEYS` (outside sanctioned allow-lists):
  - audio: `gpt-4o-transcribe-diarize` only. The full-fat ASR SKUs (`gpt-4o-transcribe`, `gpt-transcribe`, `gpt-live-transcribe`) were promoted to the allow-list in v1.16.26 when the product scope widened; diarize stays out by decision (2026-11-06); it is now on the Transcription table, so the earlier "no price" reason no longer applies
  - responses: `gpt-5-codex`, `gpt-5-pro`, `gpt-5.1-codex`, `gpt-5.1-codex-max`, `gpt-5.1-codex-mini`, `gpt-5.2-codex`, `gpt-5.2-pro`, `gpt-5.4-pro`, `gpt-5.5-pro`, `o3-deep-research`, `o3-pro`, `o4-mini-deep-research`
- ❌ Exclude: Models with `openai/` prefix, search-api variants
- ✅ Friendly name follows OpenAI's own house style: size suffixes `mini` / `nano` stay **lowercase** (`GPT-5 mini`, `GPT-5.4 nano`, `GPT-4o mini`); `GPT-4o` keeps the lowercase branded `o`; the o-series is shown as its lowercase id (`o3`, `o3-mini`, `o4-mini`); `text-embedding-3-*` is shown as the lowercase id; `gpt-5.3-codex` → `GPT-5.3-Codex` (hyphenated); dated realtime preview drops the snapshot (`gpt-4o-realtime-preview-2024-12-17` → `GPT-4o Realtime`); `GPT Realtime` uses a spaced form; segment overrides upcase `TTS` / `ASR`

#### Anthropic
- ✅ Include: Claude 4.5+ variants (Haiku, Sonnet, Opus), plus Claude 5 (Sonnet, Opus), plus special-name flagships (`claude-fable-5`, `claude-fable-5-1`, `claude-fable-5-2`, `claude-mythos-5`, `claude-mythos-5-1`, `claude-mythos-5-2`)
- ⚠️ **The 5.1 and 5.2 pairs have a different cache ratio** (5.2: $0.20 against $8). `claude-fable-5-1` / `claude-mythos-5-1` bill cache reads at **0.025x** base input ($0.25 against $10), not the usual 0.1x that `claude-fable-5` / `claude-mythos-5` pay ($1). The pricing-page footnote states it explicitly: *"0.1x base input price (0.025x on Claude Fable 5.1 and Claude Mythos 5.1)"*. Do not assume one ratio across the family
- ✅ Mythos SKUs (Project Glasswing, limited availability) were pre-staged via `ANTHROPIC_SYNTH_DATA` until upstream began carrying `claude-mythos-5` and `claude-mythos-5-1`; both now come from upstream, like their Fable twins (v1.16.44)
- ✅ Include: Dated snapshots ≥ 4.5 (e.g. `claude-opus-4-5-20251101`)
- ✅ **Introductory-price overlay** via `ANTHROPIC_SYNTH_DATA` / `apply_anthropic_synth`: when Anthropic runs a time-boxed intro price, LiteLLM upstream tracks the post-window standard tariff — we overlay the currently-effective numbers so the catalogue matches what customers actually get billed today
  - **No price overlay is active.** `ANTHROPIC_SYNTH_DATA` holds only the fast-mode corrections for `claude-opus-4-8` and `claude-opus-4-6` (fast mode is no longer offered on either). The `claude-sonnet-4-5` context-window correction left with the model (retired 2026-11-30). Its former pre-staged entries were retired in v1.16.44 once upstream carried them identically
  - The `claude-sonnet-5` introductory overlay was **retired on 2026-09-01** — and not because the window closed. Anthropic cancelled the increase: *"The $2/$10 per million input/output token pricing for Claude Sonnet 5, announced at launch as introductory pricing through August 31, 2026, is now the standard price. The previously scheduled increase to $3/$15 per million input/output tokens on September 1, 2026 will not occur."* Upstream carries the permanent rate verbatim, so the overlay had become a no-op and was deleted
  - ⚠️ **Delete an overlay once upstream catches up.** A redundant overlay is not harmless — it silently pins values the moment the vendor moves next. That is exactly how the `gpt-5.6` `*_above_272k_flex` overlays came to bill flex long-context output at $22.50/M against a real $15/M (see v1.16.18)
- ✅ Friendly name follows Anthropic's official variant-first order: `Claude {Variant} {ver}` for the standard Opus/Sonnet/Haiku family (e.g. `Claude Sonnet 5`, `Claude Sonnet 4.5`, `Claude Opus 4.7`); special-name flagships keep a capitalized fallback (`Claude Fable 5`). Dated snapshots carry **no** date suffix — they share the base model's display name (e.g. `claude-sonnet-4-5-20250929` → `Claude Sonnet 4.5`), matching platform.claude.com
- ❌ Exclude: Claude 4.1 and below versions
- ❌ Exclude: Non-claude prefixed models
- ❌ Exclude: Dated snapshots < 4.5

#### Google
- ✅ Include: Gemini 2.5+ series
- ✅ Include: `gemini-*-image*` series (e.g. `gemini-2.5-flash-image`)
- ❌ Exclude: Gemini 1.x and 2.0–2.4 series
- ❌ Exclude: Gemma models, deprecated versions
- ❌ Exclude: `imagen-*`, `flash-exp-image` (legacy/experimental image models)
- 🔀 **Routed models are priced at their target.** `gemini-3.5-flash` and `gemini-3.7-flash` are deprecated, but Google keeps the endpoints and *"automatically routes API requests"* to `gemini-3.6-flash` / `gemini-3.8-flash`. `GOOGLE_ROUTED_PRICE_SOURCES` maps each source to its target, and `apply_google_routed_prices` replaces every price field (any name containing `cost`) with the target's. Google states no billing rule for these two; for every other routed model it bills the target (*"billed at Gemini 3.8 Flash rates"*). Add a row there when Google routes another model, on the day the routing takes effect.
- ❌ Exclude (special-purpose / non-conversational, via `EXCLUDE_MODEL_KEYS`): `gemini/gemini-3.1-pro-preview-customtools`, `gemini/gemini-3.1-flash-live-preview`, `gemini/gemini-3.1-flash-tts-preview`, `gemini/gemini-3.5-live-translate-preview`, `gemini/gemini-3.5-transcribe`, `gemini/gemini-3.5-transcribe-live`. The Google scope is Gemini 2.5+ **chat**, Gemini Embedding, and `gemini-*-image*` — audio is not in it. These keys only reach the filter because the `^gemini/gemini-[3-9].*-preview$` include pattern (written to admit 3.x *chat* previews) is broader than its intent, so keeping them out is a scope decision rather than a data problem. Remove an entry here if the product scope widens to Gemini speech. The 2026-09 transcribe pair carries **no** `-preview` suffix, so nothing else keeps it out — without an explicit entry it enters the export on the next regeneration.
- ⏸️ **Deferred, not rejected:** `gemini/gemini-omni-1.1-flash`. ai.google.dev calls it *"our next-generation video generation and editing model"*, but upstream classifies it as `mode: chat` carrying only the $1.50 in / $9.00 out **text** rates. The published tariff has a second output tier — **$17.50 per M for video output** (5,792 tokens per second of 720p, ~$0.10/s) — which that shape cannot express, so importing it as chat would under-bill video output by roughly half. Admit it once the mode and the video output tier are modelled

#### Z.AI
- ✅ Include: only keys listed in `ModelSyncRules.ZAI_ALLOWED_KEYS` (reverse whitelist)
- ✅ **z.ai as source of truth** via `ZAI_SYNTH_DATA` overlay (sourced from [docs.z.ai/guides/overview/overview](https://docs.z.ai/guides/overview/overview) + [pricing](https://docs.z.ai/guides/overview/pricing)):
  - Pre-staged SKUs absent from LiteLLM are synthesised from z.ai data (GLM-5.4, GLM-5.3-FlashX, GLM-5-Turbo, GLM-4.7-FlashX, GLM-5V-Turbo, GLM-4.6V, GLM-4.6V-FlashX, GLM-OCR). GLM-5.1 / 5.2 / 5.3 were pre-staged too and now come from upstream
  - Capability flags follow z.ai's per-model guides and capability guides; see the derivation table in `ZAI_SYNTH_DATA`. `supports_response_schema` is deliberately absent on every GLM model — z.ai offers `json_object` only
  - When upstream conflicts with z.ai, z.ai wins (e.g. `zai/glm-4.5v` context = 64K per z.ai overview, not the 128K LiteLLM reports)
- ✅ Vision flag auto-inferred for keys matching `glm-*v` or `glm-ocr` when upstream omits `supports_vision`. `zai/glm-5.3-flash` is natively multimodal but its key has no `v` infix, so `_GLM_VISION_KEY` does not match it — it used to need an explicit `supports_vision: True` in `ZAI_SYNTH_DATA`; upstream now sets the flag itself, so the overlay was dropped in v1.16.29
- ✅ **`zai/glm-5.3-flash`'s 50% promotion ended 2026-09-09 24:00 UTC+8** and was reverted on schedule in v1.16.29. List price ($0.15 / $0.03 / $0.50 per M) is now what callers pay, and upstream carries exactly those numbers — so the price fields were **deleted from the overlay** rather than edited, leaving upstream to supply them
- ⚠️ **`zai/glm-5.3-flash` keeps a one-field overlay: `max_input_tokens: 1000000`, because upstream is wrong.** Upstream says `1048576` — someone read "1M" as 1024². It is one million: [docs.z.ai/guides/vlm/glm-5.3-flash](https://docs.z.ai/guides/vlm/glm-5.3-flash) spells it out in prose (*"context lengths of up to one million tokens"*), and upstream's own `zai/glm-5.2` / `zai/glm-5.3` entries — same 1M context — both say `1000000`. This is the **mirror image of the DeepSeek case** (v1.16.23), where the page said "384K" and the API really did take 384×1024. Check which unit the vendor actually spells out; neither reading is safe by default
- ❌ Exclude: `zai/glm-5-code` (not on z.ai official pricing page), other-gateway GLM (openrouter / fireworks / together / bedrock / vertex / novita / cerebras / baseten / gmi / wandb / vercel_ai_gateway / deepinfra)
- ❌ Exclude: Free-tier SKUs via Zero Price rule (e.g. `zai/glm-4.5-flash`, `glm-4.7-flash`, `glm-4.6v-flash`)

#### Bigmodel (智谱开放平台)
- ✅ Include: only keys listed in `ModelSyncRules.BIGMODEL_ALLOWED_KEYS` (reverse whitelist, 11 SKUs)
- ✅ **Pricing mirrors `zai/*` (z.ai international USD)** via `apply_bigmodel_synth`:
  - Most `bigmodel/` SKUs are pre-staged. Upstream now carries `bigmodel/glm-5.3`, `-5.3-flash` and `-5.3-flashx` (at CNY ÷ 7 prices); `apply_bigmodel_synth` overlays the mirrored zai price fields last, so the upstream values never reach the export
  - Capability flags are **derived** from the `zai/*` sibling via `CAPABILITY_MIRRORS`, never hand-written (v1.16.44)
  - `BIGMODEL_SYNTH_DATA` provides metadata only (context, capabilities); `input_cost_per_token`, `output_cost_per_token`, and `cache_read_input_token_cost` are copied from the sibling `zai/<sku>` at synth time
  - `apply_bigmodel_synth` runs **after** `apply_zai_synth` so prices reflect z.ai overlays + LiteLLM upstream (e.g. `bigmodel/glm-5` inherits `zai/glm-5`'s upstream prices; `bigmodel/glm-4.5v` inherits its z.ai cache overlay)
  - If a sibling `zai/<sku>` lacks a price field, the bigmodel SKU drops out via the zero-price filter — gaps surface instead of being silently zeroed
- ✅ Vision flag auto-inferred for `bigmodel/glm-*v` keys (same regex as zai)
- ❌ Exclude (no public API price on bigmodel.cn's pricing page, re-checked 2026-11-06): `bigmodel/glm-4.6`, `bigmodel/glm-4.5`, `bigmodel/glm-4.5-x`, `bigmodel/glm-4.5-airx`, `bigmodel/glm-4-32b-0414-128k`. bigmodel.cn's *GLM-4-AirX* is an older 8K model, not GLM-4.5-AirX. `bigmodel/glm-ocr` was admitted in v1.16.60 once bigmodel.cn listed a public price
- ❌ Exclude: Free-tier SKUs (`bigmodel/glm-4.5-flash`, `bigmodel/glm-4.7-flash`, `bigmodel/glm-4.6v-flash`) via Zero Price rule

> **Why two GLM providers?** `zai/` and `bigmodel/` describe the **same models served by two gateways** — z.ai (international) and bigmodel.cn (中国版). Pricing is currently unified to z.ai's USD tariff on both sides; the two namespaces remain distinct so downstream consumers can pick the gateway they actually call without rewriting the model key.

#### DashScope (阿里云百炼 / Alibaba Cloud Model Studio — Qwen)
- ✅ Include: only keys listed in `ModelSyncRules.DASHSCOPE_ALLOWED_KEYS` (reverse whitelist, 11 SKUs today). Upstream carries 45 `dashscope/*` keys — Qwen plus third-party models resold through Model Studio — so the whitelist is what keeps the catalogue narrow
- ✅ **Namespace rationale.** *DashScope* is the API/SDK identifier (`dashscope.aliyuncs.com`, the `dashscope` SDK, `DASHSCOPE_API_KEY`); *百炼 / Model Studio* is the product brand for the same service. Verified 2026-08-29: all 45 upstream keys use `litellm_provider: "dashscope"` **and** the `dashscope/` prefix, with no competing `bailian` / `alibaba` / `aliyun` label. Matching it means an upstream key of the same name merges cleanly rather than colliding with an invented namespace. **Not** ModelScope (魔搭), which is Alibaba's open-weights hub and has no upstream provider label at all
- ✅ **Currency: International USD, native**, sourced from [qwencloud.com/pricing/api](https://www.qwencloud.com/pricing/api). Alibaba publishes two separate books — domestic 百炼 in CNY and International in USD — and upstream's `dashscope/*` prices are the USD ones (`dashscope/qwen3.8-max` is `$2 / $6` upstream while 百炼 lists `12 / 36` CNY, which is *not* 12÷7). We match that convention. **Do not** route these through `_cny_per_m_to_usd_per_token`
- ✅ Scope is the Qwen **4** flagship (`qwen4-max`, added 2026-11-17), its open-source MoE build `qwen4-35b-a3b` (by decision on 2026-12-05), and the Qwen **3.8** and **3.7** generations — flagship text models plus, by decision on 2026-11-06, the omni model `qwen3.8-omni-flash` ($0.15 / $0.47 / $0.016 implicit cache, one rate for every input modality) and, by decision on 2026-11-14, the open-source 27B vision-language model `qwen3.8-27b`. Also, by decision on 2026-12-08, Alibaba's decision model `dashscope/decision-model` (type `decision`, $0.042 per M input, no output price, 268,288-token input; not in the table below). All prices are the **effective (post-discount)** ones — what a caller is billed today:

  | Key | Input tier | Input | Output | Implicit cache | Ctx / out | Vision |
  |---|---|---|---|---|---|---|
  | `qwen4-max` | — | $1.5 | $4.5 | $0.075 | 991,808 / 131,072 | ✅ |
  | `qwen4-35b-a3b` | — | $0.06 | $0.36 | $0.003 | 991,808 / 131,072 | ✅ |
  | `qwen3.8-flash` | — | $0.15 | $0.47 | $0.016 | 991,808 / 131,072 | ✅ |
  | `qwen3.8-max` | — | $2 | $6 | $0.25 | 991,808 / 131,072 | ✅ |
  | `qwen3.8-2.4t-a95b` | — | $2 | $6 | $0.25 | 991,808 / 131,072 | ✅ |
  | `qwen3.8-27b` | — | $0.5 | $3 | $0.1 | 991,808 / 131,072 | ✅ |
  | `qwen3.7-max` | — | $2.5 | $7.5 | $0.5 | 991,808 / 65,536 | ❌ |
  | `qwen3.7-plus` | ≤256K | $0.32 *(20% off $0.4)* | $1.28 *($1.6)* | $0.064 *($0.08)* | 991,808 / 65,536 | ✅ |
  | | 256K–1M | $0.96 *($1.2)* | $3.84 *($4.8)* | $0.192 *($0.24)* | | |
  | `qwen3.7-flash` | ≤32K | $0.03 | $0.13 | $0.006 | 991,808 / 65,536 | ✅ |
  | | 32K–256K | $0.1 | $0.4 | $0.02 | | |
  | | 256K–1M | $0.2 | $0.8 | $0.04 | | |

- ✅ **Tiered pricing (阶梯计价).** `qwen3.7-plus` and `qwen3.7-flash` bill at a unit price set by the request's total input size. Both representations are written: `tiered_pricing` carries the whole ladder (upstream's `range` + per-tier costs, extended with a per-tier `cache_read_input_token_cost` because qwencloud publishes one), and the flat `input_cost_per_token` family is set to the **highest tier**. A consumer that ignores the ladder then over-bills — visible, and the customer complains — rather than under-billing silently. Same never-under-bill rule as the DeepSeek peak tariff and the BytePlus list price
- ✅ `should_exclude_due_to_price` now recognises `tiered_pricing` via `_has_tiered_price()`, so an upstream-only tiered entry is no longer dropped as "zero price" — that bug is why upstream's own `dashscope/qwen-flash` never reached the export despite being priced
- ⚠️ **Discounts have no published end date.** Unlike the GLM-5.3-Flash overlay (which carries a 2026-09-09 deadline), qwencloud shows only strikethrough-list + live-price with no expiry, so there is no date to schedule a revert against. Each affected entry records its list price inline, making the restore a copy-paste when the promotion lapses
- 🔍 **How to tell a promotion has lapsed — read the markup, not the number.** qwencloud renders a discounted price cell as three spans (`originalPrice`, `discountedPrice`, `discountTag`); an undiscounted cell is a bare price string. A lapsed promotion and a genuine price rise look identical in the rendered text, so the cell structure is the reliable signal. `qwen3.7-max` lapsed this way on 2026-09-04 (v1.16.24)

- ✅ `dashscope/qwen3.8-max` is **whitelisted only, with no synth entry** — upstream already carries it and its prices were checked field by field against qwencloud on 2026-08-29 (`$2 / $6 / $0.25`, exact match). Adding a synth entry would only create a second place to keep in sync
- ⚠️ **Cache prices are read from the published table, never derived.** The implicit-cache ratio varies per model *and* per currency: `qwen3.8-flash` is $0.016 against $0.15 (10.7%) while `qwen3.8-max` is $0.25 against $2 (12.5%), and the CNY book differs again (`qwen3.8-flash` ¥0.1 against ¥0.8 = 12.5%). The Context Cache doc's *"typically 10% explicit / 20% implicit"* is a rule of thumb, not a tariff — do not compute cache prices from it
- ❌ Exclude **3.6 and older**: `qwen3.6-max-preview` and earlier remain out of scope. `qwen3.8-flash-next` is also excluded — it is an open-weights release on ModelScope / HuggingFace, absent from every Model Studio pricing table, so not a billable SKU
- ✅ **Cache-hit rate is the implicit-cache one.** Model Studio runs two cache modes at different rates: explicit hits bill at ~10% of standard input, implicit at ~20%. Implicit is automatic and *cannot be disabled*, so 20% (**$0.03/M**) is what an unconfigured caller actually pays — and being the higher of the two it never under-bills. Deployments that opt into explicit caching get $0.015/M
- ✅ `supports_vision: true` — confirmed on the official vision docs, which put it in the **top** image-input tier: *"Qwen3.8-Max, Qwen3.8-Flash, Qwen3.7-Plus series: Up to 2,048 images"* (vs 256 for Qwen3.7-Flash and older). ⚠️ Do **not** infer capabilities from the "选择模型 / Recommended models" page — each category there is a curated shortlist ending in 查看更多 / More, so absence from it proves nothing
- ⚠️ `max_output_tokens` (32,768) is **inferred** from the upstream flash-tier sibling `dashscope/qwen-flash`; Alibaba's per-model spec page sits behind a console SPA that could not be read. Correct it if the published figure differs
- ❌ Exclude: `qwen3.8-flash-next` and other open-weights releases — those live on ModelScope / HuggingFace and are not billable Model Studio SKUs (they carry no price and would fail the Zero Price rule anyway)
- ❌ Exclude: every other `dashscope/*` key upstream carries; whitelist is exhaustive

#### Volcengine (ByteDance Ark — Doubao Seedance video)
- ✅ Include: only keys listed in `ModelSyncRules.VOLCENGINE_ALLOWED_KEYS` (reverse whitelist, 23 SKUs: 9 Seedance video — 2.0 / Fast / Mini × {dated official ID, date-less alias}, plus Seedance 2.5 {dated + alias} and the Seedance 2.5 Flash alias — and 14 Seedream image SKUs)
- ✅ **Currency: USD/token** via the standard `output_cost_per_token[_<res>][_with_input_video]` family. Top-level `output_cost_per_token` carries the base 720p / no-input-video tier; resolution-suffixed (`_1080p` / `_4k`) and v2v-suffixed (`_with_input_video`) variants flow through under `raw_data` for tier-aware billing.
- ✅ The underlying tariff is CNY (Volcengine publishes per-million-token CNY rates tiered by resolution and v2v). USD numbers in this catalogue are produced at a policy rate of **`1 USD = 7.0 CNY`**, the same fixed rate downstream billing uses. Refresh both together if the FX policy changes.
- ✅ Prices are rounded to **4 significant digits** via `_cny_per_m_to_usd_per_token()` — matches upstream LiteLLM precision and stays reversible to the source integer CNY value (e.g. `6.571e-06 × 7.0 × 10⁶ ≈ 46 CNY/M`)
- ✅ `input_cost_per_token` is `null` (Volcengine bills only the output tokens for video, not the text prompt).
- ✅ `is_default_available = false` for all video SKUs (treated the same as image)
- ❌ Exclude: any other `volcengine/*` SKU upstream may add (chat, embedding, audio); whitelist is exhaustive
- ❌ Exclude: Volcengine chat/embedding models routed through non-Ark gateways

> **dated vs date-less alias.** Each Seedance variant ships two whitelisted keys with **identical pricing** — the dated official ID (e.g. `volcengine/doubao-seedance-2-0-260128`, the snapshot the Volcengine SDK defaults to) and the date-less alias (e.g. `volcengine/doubao-seedance-2-0`, the long-lived shortcut Volcengine's gateway resolves to "latest stable"). Downstream consumers should **pick one form per environment and stick to it** — mixing the two over the same workload causes the billing aggregator to double-count usage, and tariff updates have to be made in both places.

> **`supports_vision` semantics for video SKUs.** All Seedance entries report `supports_vision: false`. The field means **"can analyze image content to answer questions"** (a chat-vision capability), not "accepts an image as a generation reference". Image-to-video is supported (and priced via the separate `output_cost_per_token_with_input_video` tier in `raw_data`) — UIs that gate the "upload reference image" affordance on `supports_vision` will under-expose Seedance and should branch on `type == "video"` instead.

> **`volcengine_new_api` vs the `new-api/` mirror provider.** These are two distinct concepts. `volcengine_new_api` is a LiteLLM **routing-layer** label used inside a deployment's config to indicate "this Volcengine deployment sits behind a new-api relay" — it does not appear in the catalogue. Separately, the `new-api/*` prefix in this catalogue is a **catalogue-layer mirror provider**: a copy of vendor SKUs re-namespaced onto a `new-api/` prefix so consumers routing through new-api can address them by their aggregator-side names. See the `#### new-api` section for the mirror mechanic.

#### BytePlus (ByteDance Ark overseas — Dreamina Seedance video)
- ✅ Include: only keys listed in `ModelSyncRules.BYTEPLUS_ALLOWED_KEYS` (reverse whitelist, 22 SKUs: Dreamina Seedance 2.5 / 2.5 Flash / 2.0 / 2.0 Fast / 2.0 Mini and Seedream 5.5 / 5.0 Pro / 5.0 Flash / 5.0 Lite / 4.5 / 4.0, each × {dated official ID, date-less alias})
- ✅ **Seedream images (since v1.16.62), USD list price per image** from the same pricing page: `dola-seedream-5-0-pro-260628` single image **$0.045** (≤1.5K, up to 2.61 MP) / **$0.09** (>1.5K), layer decomposition **$0.0225 / $0.045**, reference images free for the first and **$0.003** from the second; `dola-seedream-5-0-flash-260915` **$0.018**; `seedream-5-0-lite-260128` **$0.035**; `seedream-4-5-251128` **$0.04**; `seedream-4-0-250828` **$0.03**; `dola-seedream-5-5-261028` (since v1.16.65) **$0.020** (≤1.5K) / **$0.035** (up to 4.62 MP), the same for layer decomposition, every reference image **$0.008**. Same key contract as the Volcengine Seedream entries. Pro and Flash carry the `dola-` prefix on both the pricing page and the Model list. `seedream-5-0-260128` is on the Model list with no price and is left out.
- ✅ The entries were added by decision (2026-11-11) and use the same per-image key contract as the Volcengine Seedream entries
- ✅ **Currency: USD/token, native.** BytePlus publishes USD per million tokens directly, so `_usd_per_m_to_usd_per_token()` is a plain `/1e6` with the same 4-significant-digit rounding. **Do not route these through `_cny_per_m_to_usd_per_token()`** — there is no FX step, and the overseas list prices are ~6–8% above the CNY-derived domestic equivalents (2.0 480P/720P: $7.00 overseas vs 46 CNY → $6.571 domestic), so the two tariffs are genuinely different numbers rather than one converted into the other.
- ✅ **Independent SKUs, not mirrors.** Unlike `new-api/*` and `ecloud_aicc/*`, `byteplus/*` entries carry their own tariff and have no `*_MIRROR_SOURCES` mapping. Same `output_cost_per_token[_<res>][_with_input_video]` field family as Volcengine.
- ✅ **List price, not the promotional price.** BytePlus runs limited-time campaigns ([docs.byteplus.com/en/docs/ModelArk/2630943](https://docs.byteplus.com/en/docs/ModelArk/2630943)) where *"N% of the list price"* means **pay N%**: Seedance 2.5 1080P at 72% until 2026-09-17, 2.0 Fast at 75% and 2.0 Mini at 40% from 2026-08-07 to 2026-10-07 (all ended; the page listed no campaign as of 2026-11-12). These discounts are **conditional** — pay-as-you-go only, prepaid resource packs excluded, and they require an account balance or AI Savings Plan at the USD 30 tier — so they are not a universal price. Storing list never under-bills and needs no revert when a campaign lapses. (Contrast `ANTHROPIC_SYNTH_DATA`, which *does* carry effective introductory prices — that discount is unconditional.)
- ✅ Pre-staged via `BYTEPLUS_SYNTH_DATA` + `apply_byteplus_synth` (injected wholesale — LiteLLM upstream carries **no** Seedance keys at all, domestic or overseas)
- ✅ 4K is officially priced for both Seedance **2.0** ($4.00 / $2.40) and, since 2026-11-16, **2.5** ($4.70 / $2.90). The earlier 2.5 estimate ($6.08 / $3.57, v1.16.12-era derivation from the 2.0 4K:1080P ratio) was replaced by the official rate in v1.16.68.
- ✅ `input_cost_per_token` is `null` and `is_default_available = false`, same as every video SKU
- ❌ Exclude: any other `byteplus/*` SKU upstream may add (the page also lists `seedance-1-5-pro-251215`, `seedance-1-0-pro-250528`, `seedance-1-0-pro-fast-251015`, `seededit-3-0-i2i-250628`, and the Seed text families); whitelist is exhaustive

> **The date-less aliases are a project convention here, not vendor-registered IDs.** Verified 2026-08-21: neither the BytePlus Model list ([1330310](https://docs.byteplus.com/en/docs/ModelArk/1330310)) nor its domestic Volcengine counterpart publishes non-dated Seedance IDs — both list only the YYMMDD-stamped forms. The alias entries exist so `byteplus/*` matches the shape downstream consumers already use for `volcengine/*`, and they carry **identical pricing** to their dated twin. The "pick one form per environment" warning in the Volcengine section applies here too.

#### new-api (aggregator mirror provider)
- ✅ Include: only keys listed in `ModelSyncRules.NEWAPI_ALLOWED_KEYS` (reverse whitelist, 9 SKUs today — all Seedance)
- ✅ **Source of truth: `NEWAPI_MIRROR_SOURCES`** maps each `new-api/<sku>` to its authoritative source key (currently `volcengine/doubao-seedance-*`). `apply_newapi_synth` runs *after* every other vendor synth so those sources are already populated; each new-api entry is a full copy of its source's raw record with only `litellm_provider` re-labelled to `"new-api"`
- ✅ Prices, context, capabilities, and modes stay in **lock-step** with the source — Volcengine tariff change → new-api mirror updates on the next sync, no manual work
- ✅ Missing sources fail silently (the mirror is skipped, its whitelist entry then drops via unsupported-provider / zero-price) — surfaces gaps instead of exporting stale duplicates
- ✅ Adding a new mirrored SKU is a two-line change: append `new-api/<sku>` to `NEWAPI_ALLOWED_KEYS` and add a `NEWAPI_MIRROR_SOURCES[...]` mapping row
- ❌ Exclude: any `new-api/<sku>` without a matching whitelist entry
- ❌ Exclude: `new-api/<sku>` whose source key isn't present in the merged catalogue after all other synths run

#### ecloud_aicc (aggregator mirror provider)
- ✅ Include: only keys listed in `ModelSyncRules.ECLOUD_AICC_ALLOWED_KEYS` (reverse whitelist, 9 SKUs today — all Seedance)
- ✅ **Same mirror mechanic as `new-api`**: `ECLOUD_AICC_MIRROR_SOURCES` maps each `ecloud_aicc/<sku>` to its authoritative source key (currently `volcengine/doubao-seedance-*`). `apply_ecloud_aicc_synth` runs at the tail of the synth chain — every source is already populated by the time it runs
- ✅ Prices / context / capabilities / mode stay in lock-step with the source (Volcengine tariff change → both `new-api/*` and `ecloud_aicc/*` refresh on next sync)
- ✅ Underscore-in-name is intentional (matches how the ecloud_aicc gateway spells its own provider identifier); the friendly-name Seedance branch handles the prefix alongside `volcengine/` and `new-api/`
- ✅ Extending: append a whitelist entry AND an `ECLOUD_AICC_MIRROR_SOURCES` row pointing at the source key (two lines)
- ❌ Exclude: any `ecloud_aicc/<sku>` without a matching whitelist entry
- ❌ Exclude: `ecloud_aicc/<sku>` whose source key isn't present in the merged catalogue after all other synths run

#### DeepSeek
- ✅ Include: only keys listed in `ModelSyncRules.DEEPSEEK_ALLOWED_KEYS` (reverse whitelist, **4 keys / 2 models** — the two SKUs on the official pricing page, plus `deepseek-v4-flash` and `deepseek-v4.1-flash` as aliases of `deepseek-flash`)
- ⚠️ **`deepseek-v4.1-flash` is a project alias, not a DeepSeek API name.** On the official page `DeepSeek-V4.1-Flash` appears **only in the MODEL VERSION row**; the callable names are exactly `deepseek-flash`, `deepseek-v4-flash`, `deepseek-v4-flash-vision-exp`, `deepseek-v4-pro`. Upstream carries no such key either — only third-party rehosts use the v4.1 spelling (`openrouter/deepseek/deepseek-v4.1-flash`, `fireworks_ai/.../deepseek-v4p1-flash`). It is carried for gateways that expose the version-style name to their own callers; **a request sent straight to api.deepseek.com under this name is expected to fail** — route it to `deepseek-flash`
- ✅ **Aliases are mirrored, never hand-written.** `deepseek-v4-flash` comes from upstream (byte-identical to `deepseek-flash` there); `deepseek-v4.1-flash` is produced by `apply_deepseek_alias`, which copies the canonical entry at build time via `DEEPSEEK_ALIAS_SOURCES`. Neither carries a literal price, so neither can drift from the canonical SKU — the failure mode that rotted six overlays in this file
- ✅ **Official DeepSeek pricing page as source of truth** ([api-docs.deepseek.com/quick_start/pricing](https://api-docs.deepseek.com/quick_start/pricing/), verified live 2026-09-04):
  - **No overlay.** LiteLLM upstream now carries every field of the official table verbatim — prices, `max_input_tokens` `1000000`, `max_output_tokens` `393216`, `supports_vision`. `DEEPSEEK_SYNTH_DATA` / `apply_deepseek_synth` were retired in v1.16.23; see the changelog for why keeping them was actively mis-billing
  - ✅ **Currency: USD, native.** The official page is denominated in USD, so nothing goes through `_cny_per_m_to_usd_per_token`. DeepSeek's own implied FX (6.818) is *not* our `7.0` policy rate — deriving USD from the CNY book under-bills by ~2.7%
  - **Peak and off-peak are both carried** (since v1.16.44). The flat fields hold the **peak** rate — the ceiling, for any consumer that ignores time of day — and `off_peak_pricing` holds the half-price rates with UTC windows: Mon–Fri `00:00–01:00`, `04:00–06:00`, `10:00–24:00`, plus all of Sat–Sun. Matches the vendor: peak is `01:00–04:00` / `06:00–10:00` UTC, Mon–Fri.
  - ⚠️ **Chinese public holidays are not modelled.** Since 2026-09-30 DeepSeek bills them off-peak "in full"; the windows know weekdays, not holidays, so holiday weekday traffic in the peak windows is billed at peak — **over**-billed 2×, never under-billed. See the calendar. Peak USD/M — V4-Flash and V4-Flash-Vision-Exp `$0.30` in (cache-miss) / `$0.006` in (cache-hit) / `$1.20` out; V4-Pro `$1.32` / `$0.044` / `$3.96`. Cache writes are free
  - ✅ **`deepseek-v4-flash` is a legacy alias, not a third model.** DeepSeek folded the Flash line into **V4.1-Flash** (vision built in) and renamed the SKU to plain `deepseek-flash`, but the old name still **resolves**: *"still accepted… served by the DeepSeek-V4.1-Flash model and billed at the Flash price."* It is carried so existing callers keep working. Upstream holds it **byte-identical** to `deepseek-flash`, so it tracks the V4.1 price automatically and cannot drift from the canonical entry — in the export the two records differ only in `model_key` and `friendly_name`
  - ⚠️ Its friendly name renders **`DeepSeek-V4-Flash`** while the model behind it is **V4.1-Flash**. The name derives from the key, and the key is the legacy one. Prefer `deepseek-flash` for anything new
  - ❌ `deepseek-v4-flash-vision-exp` stays **out** (retired v1.16.33). It names an experimental vision variant that no longer exists as a distinct model, and V4.1-Flash has vision natively — so unlike `deepseek-v4-flash` the key is actively misleading rather than merely redundant
- ❌ Exclude `deepseek-chat` / `deepseek-reasoner`: scheduled for deprecation on 2026-07-24 (currently aliases of `deepseek-v4-flash` thinking/non-thinking modes)
- ❌ Exclude `deepseek-v3` / `deepseek-v3.2` / `deepseek-r1` / `deepseek-coder`: superseded by V4, no longer listed on the official pricing page
- ❌ Exclude all bare-key forms (`deepseek-chat`, `deepseek-v4-flash`, etc.): the `deepseek/` namespace is canonical

#### Moonshot (Kimi)
- ✅ Include: only keys listed in `ModelSyncRules.MOONSHOT_ALLOWED_KEYS` (reverse whitelist, 4 SKUs)
- ✅ **Scope is exactly the "Multi-modal Model" table** of [platform.kimi.ai's Model List](https://platform.kimi.ai/docs/models) — those four SKUs and nothing else:

  | Key | Input | Output | Cache hit | Context | Source |
  |---|---|---|---|---|---|
  | `moonshot/kimi-k3` | $3.00 | $15.00 | $0.30 | 1,048,576 | upstream + overlay |
  | `moonshot/kimi-k2.7-code` | $0.95 | $4.00 | $0.19 | 262,144 | upstream + overlay |
  | `moonshot/kimi-k2.7-code-highspeed` | $1.90 | $8.00 | $0.38 | 262,144 | pre-staged |
  | `moonshot/kimi-k2.6` | $0.95 | $4.00 | $0.16 | 262,144 | **upstream** |

- ✅ **`kimi-k2.6` is whitelisted only, with no synth entry** — upstream carries it complete and matching (including `supports_vision` and `supports_video_input`), so adding one would only create a second place to keep in sync. `kimi-k3` and `kimi-k2.7-code` are now upstream too, so their `MOONSHOT_SYNTH_DATA` entries hold only what upstream lacks; `kimi-k2.7-code-highspeed` remains pre-staged, with its capability flags mirrored from `kimi-k2.7-code`
- ❌ Exclude the deprecated back catalogue that upstream still carries: `kimi-k2.5`, the `moonshot-v1-*` family (including the `-vision-preview` variants), `kimi-latest*`, `kimi-thinking-preview` and the `kimi-k2-*` previews. Moonshot retired `kimi-k2.5` and `moonshot-v1` on **2026-08-31** and the `kimi-k2` series on **2026-05-25**; calls now return 404. The whitelist is the only thing keeping them out
- ❌ Exclude bare-key forms (`moonshot.kimi-k2-thinking`) and every third-party rehost of a Kimi model (`azure_ai/`, `bedrock/`, `fireworks_ai/`, `together_ai/`, `novita/`, `deepinfra/`, …): the `moonshot/` namespace is canonical

### Global Exclusion Rules

- **Version Patterns**: Exclude date-stamped models (YYYY-MM-DD, YYYYMMDD), except claude snapshots ≥ 4.5
- **Image Variants**: Exclude size/quality variants (`low/`, `medium/`, `high/`, `standard/`, `hd/`, `auto/`, `WxH/` prefixes)
- **Preview/Legacy**: Exclude `-preview`, `-old`, `-deprecated`, `-legacy` suffixes
- **Latest Versions**: Exclude models ending with `-latest` (except `gpt-*-chat-latest` and OpenAI's plain `chat-latest`)
- **Fine-tuned**: Exclude models starting with `ft:`
- **Cloud-Specific**: Exclude Azure, Bedrock, Sagemaker variants
- **Price Validation**: Mode-aware — excludes models with zero/missing input pricing across all applicable fields

### Default Availability Rules

Each model includes an `is_default_available` field indicating default user availability:

- **Default**: `true` for all models
- **OpenAI o series** (o3, o4, o3-mini, o4-mini): `false`
- **OpenAI chat series** (gpt-*-chat-*): `false`
- **Image models** (all `image` type): `false`
- **Video models** (all `video` type): `false`

These models require special access or configuration and are not available to all users by default.

## Output Format

```json
{
  "version": "1.0",
  "source": "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json",
  "models": {
    "claude-sonnet-4-6": {
      "model_key": "claude-sonnet-4-6",
      "provider": "anthropic",
      "type": "language",
      "model_family": "anthropic",
      "friendly_name": "Claude 4.6 Sonnet",
      "is_default_available": true,
      "input_cost_per_token": 3e-06,
      "output_cost_per_token": 1.5e-05,
      "cache_read_input_token_cost": 3e-07,
      "max_input_tokens": 200000,
      "max_output_tokens": 64000,
      "supports_vision": true,
      "supports_function_calling": true,
      "supports_json_output": false
    },
    "o3": {
      "model_key": "o3",
      "provider": "openai",
      "type": "language",
      "model_family": "openai",
      "friendly_name": "o3",
      "is_default_available": false,
      "input_cost_per_token": 2e-06,
      "output_cost_per_token": 8e-06,
      "max_input_tokens": 200000,
      "max_output_tokens": 100000,
      "supports_vision": true,
      "supports_function_calling": true,
      "supports_json_output": false
    },
    "gpt-image-2": {
      "model_key": "gpt-image-2",
      "provider": "openai",
      "type": "image",
      "model_family": "openai",
      "friendly_name": "GPT Image 2",
      "is_default_available": false,
      "input_cost_per_token": 5e-06,
      "output_cost_per_token": null,
      "cache_read_input_token_cost": 1.25e-06,
      "max_input_tokens": null,
      "max_output_tokens": null,
      "supports_vision": true,
      "supports_function_calling": false,
      "supports_json_output": false
    },
    "claude-opus-4-5-20251101": {
      "model_key": "claude-opus-4-5-20251101",
      "provider": "anthropic",
      "type": "language",
      "model_family": "anthropic",
      "friendly_name": "Claude Opus 4.5",
      "is_default_available": true,
      "input_cost_per_token": 5e-06,
      "output_cost_per_token": 2.5e-05,
      "cache_read_input_token_cost": 5e-07,
      "max_input_tokens": 200000,
      "max_output_tokens": 64000,
      "supports_vision": true,
      "supports_function_calling": true,
      "supports_json_output": false
    },
    "volcengine/doubao-seedance-2-0-260128": {
      "model_key": "volcengine/doubao-seedance-2-0-260128",
      "provider": "volcengine",
      "type": "video",
      "model_family": "seed",
      "friendly_name": "Doubao-Seedance 2.0",
      "is_default_available": false,
      "input_cost_per_token": null,
      "output_cost_per_token": 6.571428571428571e-06,
      "max_input_tokens": 1024,
      "max_output_tokens": 1024,
      "supports_vision": false,
      "supports_function_calling": false,
      "supports_json_output": false,
      "raw_data": {
        "mode": "video_generation",
        "output_cost_per_token": 6.571428571428571e-06,
        "output_cost_per_token_with_input_video": 4e-06,
        "output_cost_per_token_1080p": 7.285714285714286e-06,
        "output_cost_per_token_1080p_with_input_video": 4.428571428571429e-06,
        "output_cost_per_token_4k": 3.714285714285714e-06,
        "output_cost_per_token_4k_with_input_video": 2.285714285714286e-06
      }
    },
    "zai/glm-4.5v": {
      "model_key": "zai/glm-4.5v",
      "provider": "zai",
      "type": "language",
      "model_family": "glm",
      "friendly_name": "GLM-4.5V",
      "is_default_available": true,
      "input_cost_per_token": 6e-07,
      "output_cost_per_token": 1.8e-06,
      "cache_read_input_token_cost": 1.1e-07,
      "max_input_tokens": 64000,
      "max_output_tokens": 32000,
      "supports_vision": true,
      "supports_function_calling": true,
      "supports_json_output": false
    }
  }
}
```

### `model_family`

Every entry carries `model_family`, the brand the model belongs to, independent of who hosts it. Consumers use it to group reports. The set is closed (one PR changes it, together with the snapshot test):

| `model_family` | Entries |
|---|---|
| `openai` | `openai` provider |
| `anthropic` | `anthropic` provider |
| `google` | `google` provider (Gemini and Google image models) |
| `glm` | `zai` and `bigmodel` providers |
| `deepseek` | `deepseek` provider |
| `kimi` | `moonshot` provider |
| `qwen` | `dashscope/qwen*` |
| `seed` | ByteDance Seedance / Seedream media models on `volcengine`, `byteplus`, `new-api`, `ecloud_aicc` (not the Seed LLMs, which have no pattern yet) |
| `typesafe` | `typesafe/jev-*` |
| `articulm` | Models offered under the ArticuLM name, i.e. ArticuLM's own builds (today `typesafe/articulm-d3-*`, built on the open-weight Decision 3.0 release) |
| `minimax` | MiniMax models (today `articulm/articulm-minimax-h3`) |

Single-brand providers get a default; hosts that can carry several brands (`volcengine`, `byteplus`, `dashscope`, `typesafe`, the mirror gateways) are matched by key pattern, and a key that matches no pattern fails the tests instead of being filed under the host's brand. A third-party brand that a host merely serves keeps its own family.

### `self_hosted` and `protocol`

Two top-level fields appear only on the entries they apply to, so every other record is unchanged:

- `self_hosted: true` — the offering has no price page of its own; the price is set by policy (a vendor page may still be cited as the anchor in `source`). Set on every `articulm/*` entry and on the keys in `SELF_HOSTED_KEYS` (today `typesafe/articulm-d3-mini` and `-flash`). Price audits against vendor pages should skip these entries.
- `protocol` — the gateway route-prefix name, verbatim, from a closed list (`typesafe`, `volcengine`, `openai`); new values only by PR. Emitted on self-hosted entries, where it equals `raw_data.litellm_provider`. Mirror gateways never emit it. A self-hosted entry whose route is not in the list stops the export with an error.

None of the three new fields (`model_family`, `self_hosted`, `protocol`) is ever written into `raw_data`.

## Project Structure

```
.
├── filter_models.py          # Main filtering script
├── model_sync_rules.py       # Filtering rules, synth overlays, CAPABILITY_OVERRIDES
├── capability_check.py       # Enforces the capability-overlay policy
├── drift_report.py           # Capability / price drift vs a regeneration (report-only)
├── tests/                    # pytest suite (offline)
├── .github/workflows/        # PR checks + daily upstream drift report
├── requirements-dev.txt      # Test tooling (pytest)
├── filtered_models.json      # Output file (generated)
├── LICENSE                   # MIT License
└── README.md                 # This file
```

## Data Source

`filtered_models.json` is generated from a **pinned** upstream snapshot —
`BerriAI/litellm`'s `model_prices_and_context_window.json` at the commit in
`ModelSyncRules.UPSTREAM_PIN` — so regeneration is reproducible and CI can prove
the committed file matches the rules. The live file
(`https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json`)
is used only by the drift report, to show what the next sync would bring.
Bumping the pin *is* the upstream sync; see [Checks, CI and the drift report](#checks-ci-and-the-drift-report).

## Configuration

Edit `model_sync_rules.py` to customize:

- **PROVIDERS**: Supported provider list
- **PROVIDER_EXCLUSION_RULES**: Provider-specific regex patterns
- **EXCLUDE_PATTERNS**: Global exclusion patterns
- **EXCLUDE_MODEL_KEYS**: Exact model keys to exclude
- **SYNC_CONFIG**: Retry and timeout settings

## Example Output Statistics

```
============================================================
FILTERING SUMMARY
============================================================
Total models:          2,803
Passed filters:        76
Excluded:              2,727
Pass rate:             2.7%

Exclusion breakdown:
  - Unsupported Provider: 2,471
  - Unsupported Mode: 56
  - Provider Exclusion: 58
  - Global Exclusion: 73
  - Date Pattern: 60
  - Exact Match: 6
  - Zero Price: 3
```

> `Total` includes 8 z.ai pre-staged SKUs injected by `ZAI_SYNTH_DATA` and 11 bigmodel SKUs injected by `BIGMODEL_SYNTH_DATA`. `passed` always equals `len(filter_all_models(models))`.

> `passed` always equals `len(filter_all_models(models))`. Stats and export share the same exclusion pipeline (`should_exclude_with_reason`).

## Requirements

- Python 3.10+
- Standard library only for the catalogue scripts; `pytest` (see `requirements-dev.txt`) for the test suite

## API Reference

### ModelSyncRules Class

```python
from model_sync_rules import ModelSyncRules

# Check if a model should be excluded
ModelSyncRules.should_exclude("gpt-4", "openai")  # True

# Format model name
ModelSyncRules.format_model_name("claude-sonnet-4-6", "anthropic")
# Returns: "Claude 4.6 Sonnet"

# Check if a model is default available
ModelSyncRules.is_default_available("o3", "openai")  # False
ModelSyncRules.is_default_available("gpt-5", "openai")  # True
ModelSyncRules.is_default_available("gpt-image-2", "openai", "image")  # False

# Check if a model key is an allowed claude dated snapshot (version >= 4.5)
ModelSyncRules.is_claude_dated_snapshot("claude-opus-4-5-20251101")  # True
ModelSyncRules.is_claude_dated_snapshot("claude-opus-4-1-20250805")  # False

# Exclusion with reason (for telemetry / stats)
ModelSyncRules.should_exclude_with_reason("dall-e-3", "openai")
# Returns: (True, "provider_exclusion")

# Filter a single model
result = ModelSyncRules.filter_model(model_key, model_data)

# Filter all models
filtered = ModelSyncRules.filter_all_models(all_models)

# Get filtering statistics
stats = ModelSyncRules.get_filter_stats(all_models)
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/improvement`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Model data provided by [LiteLLM](https://github.com/BerriAI/litellm)
- Inspired by the need for clean, production-ready model catalogs

## Changelog

### v1.16.91 (2026-12-12)
**Added GPT-6.3 Astra and three new healthcare configurations.** Exported total **239 → 243**. The pin stays at `fcef9cd`.

- ➕ **`gpt-6.3-astra`**, pre-staged in `PRESTAGED` from upstream main (the pinned snapshot lacks it) and checked against [the pricing page](https://developers.openai.com/api/docs/pricing) and the model page: $8 input / $0.40 cached / $40 output per M, cache writes $10 (30-minute) / $20 (12-hour); above 272K $16 / $0.80 / $60, writes $20 / $40. Batch 50% off, Fast 2x; no Ultrafast or Flex row. Text, image and audio input. `max_input_tokens` gets the family's 1,050,000 context-window overlay.
- ➕ **`gpt-6.3-astra-healthcare`, `gpt-6.1-terra-healthcare`, `gpt-6-luna-healthcare`**, pre-staged from the pricing page's healthcare rows (upstream does not carry them yet), in the same shape as the existing healthcare configurations: Responses API only, standard and >272K tariffs, cache writes, Fast 2x, no Batch / Flex / Ultrafast. 6.3 Astra Healthcare $8 / $0.40 / $40, 6.1 Terra Healthcare $1 / $0.05 / $5, 6 Luna Healthcare $0.10 / $0.01 / $0.50 (promotional, "available at least through December 31, 2026").

### v1.16.90 (2026-12-08)
**Gemini 2.5 Flash Image: dropped the unpublished audio-input price; Gemini Nano Banana 3 recorded.** Export unchanged (239). The pin stays at `fcef9cd`.

- 🧹 **`gemini/gemini-2.5-flash-image`: `input_cost_per_audio_token` removed** (was $1 per M, from upstream). [The pricing page](https://ai.google.dev/gemini-api/docs/pricing) prices input as *"(text / image)"* on every tab and the model page lists *"Inputs: Image and Text"*. Added to `GOOGLE_UNPUBLISHED_PRICE_FIELDS`.
- ℹ️ Not changed: the page's Flex image-output price ($0.0195 per image) still has no field to land in. The upstream schema has image-token tier fields for Batch only, so Flex image output keeps billing at Standard, as the rules have noted since 2026-11-12.
- ➕ **`gemini/gemini-nano-banana-3`** (shipped in #99 without a changelog entry; it took the export from 237 to 238, before v1.16.89). The successor of `gemini-3.1-flash-image`, pre-staged in `PRESTAGED` because the pinned snapshot lacks it. [The pricing page](https://ai.google.dev/gemini-api/docs/pricing): $1.50 input, $7.50 text / $30.00 image output per M (Batch $0.75 / $3.75 / $15.00), $0.0336 per 1K image. No caching, Flex or Priority tier is published.

### v1.16.89 (2026-12-08)
**Added Alibaba's Decision Model.** Exported total **238 → 239**. The pin stays at `fcef9cd`.

- ➕ **`dashscope/decision-model`**, a structured decision model for routing, moderation and validation: typed questions (choice, yes/no, score) over text and images, answered with probability distributions and confidence scores. $0.042 per M input tokens, no output price, the same in every region; input limit 268,288 ([model card](https://www.qwencloud.com/models/decision-model); the Model Studio model page shows the same price and limit, with Cache, Batches, Function Calling and Structured Output unsupported). Mode `evaluation` (type `decision`) like `gemini-decision-1` and TypeSafe Jev, on both decision routes (it is natively called with a System One-style `state` body). `model_family` is `qwen`, the Alibaba family. Not on LiteLLM upstream, so injected through `DASHSCOPE_SYNTH_DATA`.

### v1.16.88 (2026-12-08)
**Gemini 2.5 Flash Image: dropped the unpublished cache-read price; `gpt-6-cyber` long-context cache writes.** Export unchanged (237). The pin stays at `fcef9cd`.

- 🧹 **`gemini/gemini-2.5-flash-image`: `cache_read_input_token_cost` removed** (was $0.03 per M, from upstream). [The pricing page](https://ai.google.dev/gemini-api/docs/pricing) has no context caching row on any tab, and the model page says *"Caching: Not supported"* (`supports_prompt_caching` was already `false`). The field is now listed in the Google table of unpublished prices, renamed from `GOOGLE_UNPUBLISHED_TIER_FIELDS` / `apply_google_unpublished_tiers` (v1.16.87) to `GOOGLE_UNPUBLISHED_PRICE_FIELDS` / `apply_google_unpublished_prices` because it now holds more than service tiers.
- 💲 **`gpt-6-cyber`: long-context cache writes added** (shipped in #95 without a changelog entry). The pricing page's Cyber table and the model page now list $50 (30-minute) / $100 (12-hour) per M above 272K, where they used to show "-". Fields: `cache_creation_input_token_cost_above_272k_tokens`, `cache_creation_input_token_cost_above_12hr_above_272k_tokens`.

### v1.16.87 (2026-12-06)
**Gemini 3 Pro Image and Gemini 3.1 Flash Image: dropped the service-tier prices the pricing page does not publish.** Export unchanged (237). The pin stays at `fcef9cd`.

- 🧹 [The pricing page](https://ai.google.dev/gemini-api/docs/pricing) shows only the Standard tab for both models (other image models on the page do have Batch tabs). Upstream carried Batch fields for both, plus Flex and Priority for 3 Pro Image. The new `apply_google_unpublished_tiers` step drops the fields listed in `GOOGLE_UNPUBLISHED_TIER_FIELDS` (4 in total), so a consumer bills those tiers at Standard:
  - `gemini/gemini-3.1-flash-image`: every Batch field (`input_cost_per_token_batches`, `output_cost_per_token_batches`, `output_cost_per_image_token_batches`). Nothing on the page prices them.
  - `gemini/gemini-3-pro-image`: only `output_cost_per_image_token_batches`. Its text Batch / Flex / Priority prices stay, because the page says *"Text input and output is priced the same as Gemini 3.1 Pro"*, and 3.1 Pro publishes $1 / $6 (Batch and Flex) and $3.60 / $21.60 (Priority), matching upstream.
- The Standard prices still match the page: $2 in / $12 out / $120 per M image tokens ($0.134 per 1K/2K image) and $0.50 / $3 / $60 ($0.067 per 1K image).
- ✅ New tests: the listed fields are absent, and 3 Pro Image keeps the 3.1 Pro text tiers.

### v1.16.86 (2026-12-05)
**README catch-up for the GPT-5.6 Sol price rise and the 2026-11-30 / 12-01 retirements.** Export unchanged (237). The pin stays at `fcef9cd`.

That change shipped just before v1.16.85 without a changelog entry; it took the export from **240 → 236**. Recorded here:

- 💲 **`gpt-5.6-sol` and its `gpt-5.6` alias: price rise applied.** The promotion ended on 2026-11-30. [The pricing page](https://developers.openai.com/api/docs/pricing) now lists $5 in / $0.50 cached / $6.25 30-minute write / $12.50 12-hour write / $30 out per M ($10 / $1 / $12.50 / $25 / $45 above 272K), with Batch and Flex at half and Fast at double. The pinned upstream still carries the old $4 / $20 tariff, so the page values are overlaid until the next pin bump. The row is gone from the time-boxed price table.
- ➖ **`gpt-image-1.5`, `gpt-image-1-mini` removed.** OpenAI shut both down on 2026-12-01 (replacement `gpt-image-2.6-sunburst` / `-flare`). Excluded by exact key; their overlays are dropped.
- ➖ **`claude-sonnet-4-5` and `claude-sonnet-4-5-20250929` removed.** Anthropic retired them on 2026-11-30 (replacement `claude-sonnet-5-5`). Excluded; the context-window overlay and capability mirror are dropped. The row is gone from the deprecation calendar.
- 📝 README examples (model types, export sample, `is_default_available`, dated-snapshot example) now use models still in the export.

### v1.16.85 (2026-12-05)
**Added Qwen4-35B-A3B.** Exported total **236 → 237**. The pin stays at `fcef9cd`.

- ➕ **`dashscope/qwen4-35b-a3b`**, the open-source sparse MoE build of Qwen 4 (35B total, ~3B active): $0.06 in / $0.36 out / $0.003 implicit cache per M, one flat rate, 991,808 / 131,072 tokens, text, image and video input ([model card](https://www.qwencloud.com/models/qwen4-35b-a3b); the Model Studio International price table shows the same $0.06 / $0.36 single tier). Not on LiteLLM upstream, so injected through `DASHSCOPE_SYNTH_DATA`. Explicit-cache prices are not modelled, as for its siblings.

### v1.16.84 (2026-12-04)
**Review follow-ups for the ArticuLM release.** Export unchanged (240). The pin stays at `fcef9cd`.

- 🛡️ A self-hosted entry whose route is not in `PROTOCOLS` now stops the export with an error, instead of relying on the tests alone.
- ✅ New test pins the export field order (`self_hosted` / `protocol` sit between `supports_json_output` and `raw_data`).
- 📝 `self_hosted` wording: the offering has no price page of its own; a vendor page may still be the cited anchor.

### v1.16.83 (2026-12-01)
**New provider ArticuLM (self-hosted models), first entry MiniMax H3; new top-level fields `self_hosted` and `protocol`.** Exported total **239 → 240**. The pin stays at `fcef9cd`.

- ➕ **`articulm/articulm-minimax-h3`**: MiniMax H3 video, $1.00 per M output tokens (a policy price anchored to MiniMax's public 768P rate of $0.08 per second; 480p billed at the same per-token rate). `provider: articulm` via the new `PROVIDER_BY_KEY_PREFIX`, `raw_data.litellm_provider: volcengine`, `protocol: volcengine`, `self_hosted: true`, `model_family: minimax`. Allowlisted by `ARTICULM_ALLOWED_KEYS` ahead of the provider rules.
- 🏷️ **`typesafe/articulm-d3-mini`, `typesafe/articulm-d3-flash`**: `self_hosted: true` and `protocol: typesafe` added (`SELF_HOSTED_KEYS`). Key, provider, `raw_data` and price unchanged.
- ✅ New tests: provider follows the route except for listed prefixes; ArticuLM keys are exported with a positive price; `self_hosted` / `protocol` invariants; new fields never in `raw_data`; leaf names unique across providers except the `{zai, bigmodel}` and `{volcengine, new-api, ecloud_aicc}` mirror groups, which must match on price, type and family; every `source` is a public HTTPS vendor page.

### v1.16.82 (2026-12-01)
**New top-level field `model_family` on every entry.** Exported total unchanged (239). The pin stays at `fcef9cd`.

- ➕ **`model_family`** names the brand a model belongs to, independent of who hosts it, for grouping reports. Closed set: `openai`, `anthropic`, `google`, `glm`, `deepseek`, `kimi`, `qwen`, `seed`, `typesafe`, `articulm`, `minimax` (see *Output Format → `model_family`*). `typesafe/articulm-d3-*` are `articulm`, not `typesafe`.
- No other field changes: `provider`, `raw_data` and every price are byte-identical to v1.16.81; the only difference in each record is the added key.

### v1.16.81 (2026-12-01)
**Retired the three Volcengine Seedream models that reached end of service.** Exported total **245 → 239**. The pin stays at `fcef9cd`.

- ❌ **`volcengine/doubao-seedream-4-5` (+ `-251128`), `volcengine/doubao-seedream-5-0-lite` (+ `-260128`), `volcengine/doubao-seedream-5-0` (+ `-260128`)**: Volcengine's [model deprecation notice](https://docs.volcengine.com/docs/zh/ark/model-deprecation-notice.md) lists EOS on 2026-11-24 14:00 (UTC+8) with the system action "关停" (image models are not auto-migrated; suggested replacement `doubao-seedream-5-0-pro-260628`). All three are also gone from the pricing page and the Model list. Removed from the allowlist and the price map; the now-unused flat templates go too.
- Kept: `volcengine/doubao-seedream-4-0-250828` (on EOS the platform swaps it to `-20260415` at the same price) and every `byteplus/` Seedream SKU (separate tariff, still sold; `seedream-5-0-lite` was only deactivated in eu-west-1).

### v1.16.80 (2026-12-01)
**Seedream 5.5 top output band added.** Exported total unchanged (245). The pin stays at `fcef9cd`.

- 💲 **`volcengine/doubao-seedream-5-5` (+ `-261028`), `byteplus/dola-seedream-5-5` (+ `-261028`)**: both pricing pages now list a third output band for images above 4.63M px (up to 8.30M px, 2880²): Volcengine ¥0.52 per image (stored ÷ 7.0), BytePlus $0.079. Stored under the new keys `output_cost_per_image_above_2k` and `output_cost_per_image_layer_decomposition_above_2k` (the page gives one price for single-image and layer decomposition). `..._above_1_5k` now covers only 2.61M-4.63M px.
- ⚠️ **New key for downstream readers.** A cost calculator that does not know `..._above_2k` keeps billing >4.63M px images at the `..._above_1_5k` rate (¥0.23 / $0.035), i.e. under-bills that band until it reads the new key.

### v1.16.79 (2026-12-01)
**`gemini-4-argon` doubled price now actually exported; Opus 4.6 fast mode removed.** Exported total unchanged (245). The pin stays at `fcef9cd`.

- 💲 **`gemini/gemini-4-argon`**: v1.16.78 doubled the `PRESTAGED` record, but the pinned snapshot already carries this key, and `PRESTAGED` only injects absent keys, so the export kept the old $2 / $10 rate. The doubled prices (Standard $4 / $20 / $0.20 cached; Batch and Flex $2 / $10 / $0.10; Priority $7.20 / $36 / $0.36) now sit in a `GOOGLE_SYNTH_DATA` overlay, which wins over upstream, and the inert `PRESTAGED` record is deleted. `gemini-4-carbon` is not in the snapshot, so its v1.16.78 change was already exported.
- 🔧 **`claude-opus-4-6`, `claude-opus-4-6-20260205`**: `supports_speed` → false. The fast-mode docs list only Fable 5.2, Mythos 5.2, Opus 5.5 and Opus 5. Set on the alias, mirrored to the dated key; allowlisted in `CAPABILITY_OVERRIDES`; retire with the Opus 4.8 overlay at the next pin bump.

### v1.16.78 (2026-12-01)
**Dated Gemini price changes applied; Opus 4.8 fast mode removed.** Exported total unchanged (245). The pin stays at `fcef9cd`.

- 💲 **`gemini/gemini-4-argon`, `gemini/gemini-4-carbon`**: the introductory rate ended on November 30. The pricing page now lists, per M: Standard $4 / $20 / $0.20 cached; Batch and Flex $2 / $10 / $0.10; Priority $7.20 / $36 / $0.36. Every price field in both `PRESTAGED` records is doubled to match.
- 💲 **`gemini/gemini-2.5-pro`, `gemini/gemini-2.5-flash`**: from 2026-12-01 the deprecations page routes them to `gemini-3.8-flash` and `gemini-3.5-flash-lite`, *"billed at"* the target's rates. Both are added to `GOOGLE_ROUTED_PRICE_SOURCES`. The 2.5 Pro Flex >200K overlay is dropped, because routed prices replace every price field. `gemini-2.5-flash-lite` is not deprecated and keeps its own price.
- 🔧 **`claude-opus-4-8`**: the fast-mode docs list only Fable 5.2, Mythos 5.2, Opus 5.5 and Opus 5, and the fast-mode price table has no Opus 4.8 row. `supports_fast_mode` and `supports_speed` are set to false and the `fast` multiplier is dropped. Both overrides are allowlisted in `CAPABILITY_OVERRIDES`. Upstream main already carries this, so retire the overlay at the next pin bump.
- The two calendar rows dated 2026-12-01 are removed.

### v1.16.77 (2026-11-27)

- ➕ **Added `volcengine/doubao-seedream-4-0-260415`**, the primary Seedream 4.0 ID on the official Volcengine Model list (`doubao-seedream-4-0-20260415`, already carried, is its alternate ID). ¥0.20 per output image with input images free, the same `_SEEDREAM_FLAT_020` record as the other Seedream 4.0 keys. Injected via `VOLCENGINE_SYNTH_DATA` because the pinned snapshot does not carry it yet.
- The other new upstream `volcengine/` keys (`dola-seedream-*`, bare `seedream-*`) are BytePlus IDs; they are not on the Volcengine Model list and stay out.

### v1.16.76 (2026-11-23)
**`gpt-6-rosalind` repriced to the pricing page.** Exported total unchanged. The pin stays at `fcef9cd`.

- 💲 The Specialized models table on [the pricing page](https://developers.openai.com/api/docs/pricing) lists promotional pricing *"at least through December 31, 2026"*: short context $10 in / $1.00 cached / $50 out, cache writes $12.50 (30-minute) / $25 (12-hour); long context $20 / $2.00 / $75, writes $25 / $50. The pinned upstream record still carried the earlier $15 / $1.50 / $75 tariff, every field 1.5× the page, so Rosalind requests were over-billed by 50%. `OPENAI_SYNTH_DATA` carries all ten fields. Upstream main fixes only the three short-context fields, so keep the long-context and cache-write fields at the next pin bump.

### v1.16.75 (2026-11-23)
**Added the two Decision 3.0 models under `typesafe/`.** Exported total **238 → 240**. The pin stays at `fcef9cd`.

| Key | Model | Input per M tokens | Output |
|---|---|---|---|
| `typesafe/articulm-d3-mini` | [vllm-sr/d3-mini](https://huggingface.co/vllm-sr/d3-mini), 4.54B | $0.021 | free |
| `typesafe/articulm-d3-flash` | [vllm-sr/d3-flash](https://huggingface.co/vllm-sr/d3-flash), 8.39B | $0.042 | free |

- **Not TypeSafe models.** Open-weight (Apache-2.0) decision models from the vLLM Semantic Router project, self-hosted behind a System One endpoint. They sit under `typesafe/` because that is the provider a proxy routes `/v1/systemone` upstreams through; the `articulm-` prefix keeps them apart from Jev in names and reports.
- **Prices are policy, not a vendor tariff** (there is none): Jev's $0.042 per M input tokens for d3-flash, half that for d3-mini (about half the parameters); output free like every decision model. No upstream data will ever move them.
- Mode `evaluation` (type `decision`), both decision routes, `supports_vision` and `supports_video_input` (the model cards: text or JSON plus images and videos), input limit 32,768 tokens (the longest input the model cards document).

### v1.16.74 (2026-11-23)
**Pre-staged GLM-5.4 ahead of its release.** Exported total **236 → 238**. The pin stays at `fcef9cd`.

- ➕ `zai/glm-5.4` and its domestic mirror `bigmodel/glm-5.4`. GLM-5.4 is not yet on [docs.z.ai pricing](https://docs.z.ai/guides/overview/pricing), [docs.bigmodel.cn pricing](https://docs.bigmodel.cn/cn/guide/start/pricing) or upstream (checked 2026-11-23), so this is the same move as the GLM-5.3 pre-stage in v1.16.10.
- ⚠️ **Price and specs deliberately mirror GLM-5.3, by request**: $1.4 in / $0.26 cached / $4.4 out per M, 1M context, 128K output, and GLM-5.3's capability flags. The one difference is **`supports_vision: true`**, also by request. None of this is vendor-published. Replace it with z.ai's figures once GLM-5.4 is listed.
- `bigmodel/glm-5.4` carries only its context window. Prices come from `zai/glm-5.4` via `apply_bigmodel_synth`, and flags via `CAPABILITY_MIRRORS`, so the later correction is made in one place.

### v1.16.73 (2026-11-22)
**Added the dated Volcengine IDs of Seedance 2.5 Flash and Seedream 5.5.** Exported total **232 → 236**. The pin stays at `fcef9cd`.

- ➕ The Volcengine [Model list](https://www.volcengine.com/docs/82379/1330310) now names both dated IDs, which earlier releases left out because only the date-less alias was on an official page. Each dated key shares its alias's record, and the prices are unchanged (checked against the 图片生成模型 and 视频生成模型 tables of the [pricing page](https://www.volcengine.com/docs/82379/1544106) on 2026-11-22):
  - `volcengine/doubao-seedance-2-5-flash-261115`: 480p / 720p only, ¥46 / ¥28 per M tokens without / with input video (USD at the 7.0 policy rate). It is also mirrored to `new-api/` and `ecloud_aicc/`, like every other dated Seedance ID.
  - `volcengine/doubao-seedream-5-5-261028`: ¥0.13 / ¥0.23 per output image, ¥0.05 per reference image.
- These match the BytePlus side, which already carries `dreamina-seedance-2-5-flash-261115` and `dola-seedream-5-5-261028`.

### v1.16.72 (2026-11-20)
**Added Gemini 4 Neon and GPT-Live 1.1.** Exported total **230 → 232**. The pin stays at `fcef9cd`.

- ➕ Both are pre-staged in `PRESTAGED`, copied from upstream main `1d0b0c0` and checked against the vendor pricing pages:
  - `gemini/gemini-4-neon` ([pricing](https://ai.google.dev/gemini-api/docs/pricing), [model page](https://ai.google.dev/gemini-api/docs/models/gemini-4-neon)): $3.00 in / $15.00 out (incl. thinking) / $0.15 cache per M; Batch and Flex $1.50 / $7.50 / $0.075; Priority $5.40 / $27.00 / $0.27. No prompt-length tiers and no dated price. Thinking low / medium / high / xhigh (no minimal), implicit caching only, 1,048,576 context.
  - `gpt-live-1.1` ([pricing](https://developers.openai.com/api/docs/pricing)): $0.05 / minute active, billed per second, the same rate as `gpt-live-1`. The $0.02 / minute standby rate is not modelled, as for `gpt-live-1`.

### v1.16.71 (2026-11-18)
**`gpt-6-astra-law` gains its >272K prices.** Exported total unchanged. The pin stays at `fcef9cd`.

- 💲 The "Legal model configurations" row on [the pricing page](https://developers.openai.com/api/docs/pricing) lists $20 in / $2.00 cached / $75 out per M above 272K input tokens. The pinned upstream record has no long-context fields, so long requests were priced at the short-context rate ($10 / $1 / $50): input and cache under-billed by 50%, output by 33%. `OPENAI_SYNTH_DATA` carries the three fields; upstream main has the same values, so drop the entry at the next pin bump.

### v1.16.70 (2026-11-18)
**Added GPT-6.2 Astra, GPT-6.2 Sol and GPT-6.2 Astra for Law.** Exported total **227 → 230**. The pin stays at `fcef9cd`.

- ➕ All three are pre-staged in `PRESTAGED`, copied from upstream main `1b07f26` and checked against [the pricing page](https://developers.openai.com/api/docs/pricing) and the 6.2 Astra / 6.2 Sol model pages. Per M, ≤272K / >272K (input and cache 2×, output 1.5×):
  - `gpt-6.2-astra`: $8 in / $0.40 cached / $40 out, cache writes $10 (30-minute) / $20 (12-hour); >272K $16 / $0.80 / $60.
  - `gpt-6.2-sol`: $2 / $0.10 / $10, cache writes $2.50 / $5; >272K $4 / $0.20 / $15.
  - Batch 50%, Fast 2× (upstream's `*_priority`), Ultrafast 3× until 2027-02-28 and 6× after (now in the time-boxed calendar). Neither is in the Flex table, so no `*_flex` prices. Regional processing +10%.
  - `gpt-6.2-astra-law`: the "Legal model configurations" row at the 6.2 Astra tariff, promotional *"at least through December 31, 2026"*. No model page and no Batch / Fast / Ultrafast rows, so like `gpt-6-astra-law` it carries the standard and long-context prices only and keeps upstream's capability flags and 922,000 input limit.
- 📐 6.2 Astra and 6.2 Sol get the family's 1,050,000 context-window overlay.
- Upstream's `fedramp_uplift_multiplier` is left out, as for the rest of the GPT-6 family until the next pin bump.

### v1.16.69 (2026-11-17)
**Added Qwen4-Max.** Exported total **226 → 227**. The pin stays at `fcef9cd`.

- ➕ **`dashscope/qwen4-max`**, the Qwen 4 flagship (GA): $1.5 in / $4.5 out / $0.075 implicit cache per M, single tier, 991,808 / 131,072 tokens (non-thinking limits), text, image and video input ([pricing](https://www.qwencloud.com/pricing/api), International; the [model page](https://www.alibabacloud.com/help/en/model-studio/qwen4-max) shows the same $1.5 / $4.5 for 0 < tokens ≤ 1M). Upstream main carries the key with the same price but no cache-read rate; the pinned snapshot lacks it, so the full record lives in `DASHSCOPE_SYNTH_DATA`. On the pin bump, trim that entry to the cache-read price instead of deleting it. Explicit-cache prices are not modelled, as for its siblings.

### v1.16.68 (2026-11-16)
**Seedance 2.5 4K is now officially priced; the estimates are replaced.** Exported total unchanged. The pin stays at `fcef9cd`.

| Key | 4K without input video | 4K with input video | Before (estimate) |
|---|---|---|---|
| `volcengine/doubao-seedance-2-5` / `-260628` (and the new-api / ecloud_aicc mirrors) | 31 CNY/M | 19 CNY/M | 39 / 24 |
| `byteplus/dreamina-seedance-2-5-260628` / `dreamina-seedance-2-5` | $4.70/M | $2.90/M | $6.08 / $3.57 |

- **Sources:** the 视频生成模型 table on [volcengine.com/docs/82379/1544106](https://www.volcengine.com/docs/82379/1544106?lang=zh) (updated 2026-11-16) and both tabs (input without / with video) of the video table on [docs.byteplus.com/en/docs/ModelArk/1544106](https://docs.byteplus.com/en/docs/ModelArk/1544106) (updated 2026-11-16), read with a headless browser. The Volcengine price example agrees: 4K 16:9, 5 s, no video input, 30.13 CNY.
- **Effect:** 4K Seedance 2.5 requests were over-billed against the estimate (the official 4K rates are 19–23% lower); they now bill at the official rate. Every other Seedance tier, and Seedance 2.5 Flash, matched the pages.

### v1.16.67 (2026-11-15)
**Added Seedance 2.5 Flash on Volcengine and BytePlus, plus the two gateway mirrors.** Exported total **221 → 226**. The pin stays at `fcef9cd`.

| Key | 480P/720P per M tokens (no video / with video input) |
|---|---|
| `volcengine/doubao-seedance-2-5-flash` (+ `new-api/` and `ecloud_aicc/` mirrors) | ¥46 / ¥28 (USD at the 7.0 policy rate) |
| `byteplus/dreamina-seedance-2-5-flash-261115` / `dreamina-seedance-2-5-flash` | $7.0 / $4.3 |

- **Sources:** the 视频生成模型 table on [volcengine.com/docs/82379/1544106](https://www.volcengine.com/docs/82379/1544106?lang=zh) (updated 2026-11-13) and the video table on [docs.byteplus.com/en/docs/ModelArk/1544106](https://docs.byteplus.com/en/docs/ModelArk/1544106), both read on 2026-11-15. Both price examples mark 1080P as not supported, so only the 480P/720P tier is carried, like 2.0 Fast and Mini. Online inference only.
- **IDs:** the Volcengine pricing page names only `doubao-seedance-2.5-flash`, so only the date-less ID is added, the same as Seedream 5.5. The BytePlus ID comes from its pricing page. This resolves the v1.16.63 deferral.
- **Volcengine audit:** every other Seedance and Seedream price matched the live pricing page. Seedance 2.5 still has no official 4K tier, so the 4K estimate stays.

### v1.16.66 (2026-11-14)
**Gemini Decision 1, Qwen3.8-27B, and image input for TypeSafe Jev.** Exported total **219 → 221**. The pin stays at `fcef9cd`.

- ➕ **`gemini/gemini-decision-1`**, Google's decision model for the Decisions API: typed questions over text, images, video, audio and PDFs, answered with probabilities and zero output tokens. $0.10 per M input tokens for every modality, output free, no context caching, no Batch ([pricing page](https://ai.google.dev/gemini-api/docs/pricing)); input limit 262,144 tokens (model page). Stored with mode `evaluation`, so it exports as type `decision` like Jev; upstream main calls the mode `decisions`, which this catalogue does not use, so the full record stays in `GOOGLE_SYNTH_DATA`. On the pin bump that brings the key in, trim that entry to `mode` (drop the `supports_*` flags `capability_check` reports as redundant) instead of deleting it, or the model drops out of the export. Listed on both decision routes (`/v1/decisions`, `/v1/systemone`) like every decision model.
- ➕ **`dashscope/qwen3.8-27b`**, the open-source 27B vision-language build of Qwen 3.8: $0.5 in / $3 out / $0.1 implicit cache per M, 991,808 / 131,072 tokens, text, image and video input ([model card](https://www.qwencloud.com/models/qwen3.8-27b); the Model Studio International price table shows the same $0.5 / $3). The qwencloud API pricing table does not list it yet. Explicit-cache prices are not modelled, as for its siblings.
- 🔧 **`typesafe/jev-*` now `supports_vision: true`.** [docs.typesafe.ai/models](https://docs.typesafe.ai/models) lists "Input: Text, images" for Jev 1.14 and 1.13 ("PNG and JPEG images anywhere in the request"); `jev-latest` and `jev-preview` are aliases of 1.14. Upstream does not define the flag, so a new `TYPESAFE_SYNTH_DATA` overlay sets it and the four pairs are allowlisted in `CAPABILITY_OVERRIDES`.

### v1.16.65 (2026-11-13)
**Added Seedream 5.5 on Volcengine and BytePlus.** Exported total **216 → 219**. The pin stays at `fcef9cd`.

| Key | Output image (≤1.5K, up to 2.61 MP / 2.61-4.63 MP) | Input image |
|---|---|---|
| `volcengine/doubao-seedream-5-5` | ¥0.13 / ¥0.23 (USD at the 7.0 policy rate) | ¥0.05 each |
| `byteplus/dola-seedream-5-5-261028` / `dola-seedream-5-5` | $0.020 / $0.035 | $0.008 each |

- **Sources:** the 图片生成模型 table on [volcengine.com/docs/82379/1544106](https://www.volcengine.com/docs/82379/1544106?lang=zh) (updated 2026-11-12) and the image table on [docs.byteplus.com/en/docs/ModelArk/1544106](https://docs.byteplus.com/en/docs/ModelArk/1544106), read with a headless browser on 2026-11-13. The BytePlus ID comes from its Model list.
- **Fields:** the 5.0 Pro key contract. Unlike 5.0 Pro, every reference image is billed (no free first image), so `input_cost_per_image` is the exact rate here, not a marginal one. Both pages give one price per band for single-image and layer-decomposition requests, so the layer-decomposition keys repeat the single-image bands.
- **IDs:** the Volcengine pricing page names only `doubao-seedream-5-5`, and its Model list does not show 5.5 yet, so the dated Volcengine ID is not added.

### v1.16.64 (2026-11-13)
**Gemini 4 Hydrogen, OpenAI `chat-latest`, and the 2026-11-13 OpenAI audit.** Exported total **214 → 216**. The pin stays at `fcef9cd`.

- ➕ **`gemini/gemini-4-hydrogen`** (on the Gemini models page and pricing page). Pre-staged from upstream main `32cb45a`: $1.50 in / $7.50 out / $0.075 cached; Batch and Flex $0.75 / $3.75 / $0.0375; Priority $2.70 / $13.50 / $0.135. The pricing page gives no end date for this rate. Implicit caching only.
- ➕ **`chat-latest`** (the current ChatGPT model, Specialized table of the OpenAI pricing page): $5.00 in / $30.00 out / $0.50 cached, not on the deprecations page. It is already in the pinned snapshot but has no `gpt-` prefix, so the `^gpt-.*-chat-latest$` include pattern missed it and the generic `-latest` rule dropped it. It is now admitted by an exact `^chat-latest$` include.
- ⏸️ **Not added:** `gemini/gemini-omni-1.2-flash`, the successor of the already-deferred `gemini-omni-1.1-flash` (which routes to it from 2026-12-03). Upstream now carries its $12 / M video output tier, but still as mode `chat`, so it is excluded by exact key until the video mode is decided.
- 🔎 **OpenAI audit:** every OpenAI price matched the live pricing page (Standard, Batch, Flex, Fast and Ultrafast tiers, image, realtime, audio, transcription and specialized tables). No OpenAI model is past its shutdown date. The calendar now lists the `gpt-image-2` shutdown (2027-02-10) and the replacements OpenAI currently recommends.

### v1.16.63 (2026-11-12)
**Price fixes from the 2026-11-12 re-audit, Gemini 4 Carbon, and a public-repo cleanup.** Exported total **213 → 214**. The pin stays at `fcef9cd`.

A full re-audit of every provider against its live pricing page found these. Every other price matched: Anthropic, Z.ai / Bigmodel, DashScope, Kimi, DeepSeek, TypeSafe, Volcengine and BytePlus.

| Key | Fix | Effect |
|---|---|---|
| `gpt-6-cyber` | Adds >272K prices: $40 in / $150 out / $4 cached | The pricing page began listing them after v1.16.60. Long prompts were under-billed by about 50% on input and 33% on output |
| `gemini/gemini-3.5-flash-lite` | Batch cache read $0.02 → **$0.015** | Over-billed by about 33%. Flex stays at $0.02 |
| `gemini/gemini-2.5-pro`, `gemini/gemini-3.1-pro-preview` | Adds Flex >200K: $1.25 / $7.50 / $0.25 and $2.00 / $9.00 / $0.40 | **Correction to v1.16.57**, which claimed "Batch / Flex >200K tiers" but brought in Batch only |
| `gemini/gemini-2.5-flash-image` | Adds `output_cost_per_image_token_batches` $15 / M and `_priority` $54 / M | Matches the page's $0.0195 and $0.0702 per image at 1290 tokens. Flex ($0.0195) has no upstream image-token field |
| `gpt-5.6` | Adds Batch 12-hour cache writes ($5, or $10 above 272K) | Brings it in line with `gpt-5.6-sol`, whose tariff it shares |

- ➕ **`gemini/gemini-4-carbon`** (GA 2026-11-10, *"our most capable reasoning model"*). Pre-staged from upstream main `52d1c4c` at today's introductory rate: $2 in / $10 out / $0.10 cached; Batch and Flex $1 / $5 / $0.05; Priority $3.60 / $18 / $0.18. **Every tier doubles on 2026-12-01**, the same as Argon, and the change is in the calendar. Implicit caching only; no Free tier.
- ⏸️ **Not added:**
  - `gemini-decision-1` (2026-11-11, $0.10 in, output free): it needs a decision on `mode` (upstream uses `decisions`, this catalogue uses `evaluation`).
  - Seedance 2.5 Flash (Volcengine `doubao-seedance-2.5-flash` ¥46 / ¥28, BytePlus `dreamina-seedance-2-5-flash-261115` $7.0 / $4.3): it is priced on both pricing pages but on neither model list yet.
  - Seedream 5.5 has no model ID on either platform.
- 📝 **Docs:** the BytePlus Seedance campaign ran until 2026-10-07 and has ended. The DeepSeek Flash model version is now V4.1-Flash-1017.
- 🔒 **Public-repo cleanup.** Comments, tests and this README no longer name private projects, internal repositories, ticket numbers or internal file paths; such dependencies are described generically. `CLAUDE.md` now records the rule.

### v1.16.62 (2026-11-11)
**Added BytePlus Seedream images: 5 models × {dated + alias}.** Exported total **203 → 213**. The pin stays at `fcef9cd`.

| Key (dated / alias) | Output per image | Input images |
|---|---|---|
| `byteplus/dola-seedream-5-0-pro-260628` / `dola-seedream-5-0-pro` | single image $0.045 (≤1.5K) / $0.09 (>1.5K); layer decomposition $0.0225 / $0.045 | 1st free, $0.003 from the 2nd |
| `byteplus/dola-seedream-5-0-flash-260915` / `dola-seedream-5-0-flash` | $0.018 | free |
| `byteplus/seedream-5-0-lite-260128` / `seedream-5-0-lite` | $0.035 | free |
| `byteplus/seedream-4-5-251128` / `seedream-4-5` | $0.04 | free |
| `byteplus/seedream-4-0-250828` / `seedream-4-0` | $0.03 | free |

- **Source:** [docs.byteplus.com/en/docs/ModelArk/1544106](https://docs.byteplus.com/en/docs/ModelArk/1544106), read with a headless browser on 2026-11-11. The values are USD-native list prices. The campaign page has no Seedream discount.
- **IDs:** the `dola-` prefix on Pro and Flash now appears on both the pricing page and the Model list, which settles the mismatch from v1.16.60. `seedream-5-0-260128` is listed without a price and is not added. Domestic Volcengine already carries all six Seedream models, so nothing changes there.
- **Fields:** the same key contract as the Volcengine Seedream entries (`output_cost_per_image`, the four band keys, `input_cost_per_image` on Pro only), built from shared templates so that an alias and its dated twin cannot drift.
- **Display names:** the BytePlus formatter now follows each ID's brand (*Dola Seedream 5.0 Pro*, *Seedream 4.5*, *Dreamina Seedance 2.5*) and falls through to the generic formatter for other keys.

### v1.16.61 (2026-11-10)
**Added Claude Fable 5.2 and Claude Mythos 5.2.** Exported total **201 → 203**. The pin stays at `fcef9cd`.

| Key | Input / output | Cache writes 5m / 1h | Cache hits | Batch | Fast mode |
|---|---|---|---|---|---|
| `claude-fable-5-2` | $8 / $40 | $10 / $16 | $0.20 (0.025x) | $4 / $20 | $16 / $80 |
| `claude-mythos-5-2` | same | same | same | same | same |

- Both are pre-staged in `PRESTAGED` and checked against [platform.claude.com pricing](https://platform.claude.com/docs/en/about-claude/pricing). They are cheaper than the 5.1 pair ($10 / $50).
- `claude-fable-5-2` is copied verbatim from upstream main `9e80943`.
- `claude-mythos-5-2` (limited availability): upstream carries only Bedrock keys for it. The record is Fable 5.2's without `supports_web_search`, because upstream's own `claude-mythos-5-1` / `claude-fable-5-1` differ in exactly that flag. Fast mode is kept, since the pricing page says Mythos 5.2 has it on the Claude API. This is an inference; replace it with upstream's record when the pin brings `claude-mythos-5-2` in, and delete both `PRESTAGED` entries then.
- Sweep on 2026-11-10: no other provider has a new model. Upstream main's new `*-latest` aliases (`claude-opus-latest`, `gpt-sol-latest`, …) stay out under the `-latest` rule.

### v1.16.60 (2026-11-06)
**New models from an all-provider sweep.** Exported total **196 → 201**. The pin stays at `fcef9cd`.

| Key | Price per M | How it got in | Source |
|---|---|---|---|
| `gpt-6-cyber` | $20 in / $2 cached / $100 out; cache writes $25 (30-min) / $50 (12-hour) | `PRESTAGED`, copied from upstream main `5085022`; the context window is set to 1,050,000 like the rest of GPT-6 | [model page](https://developers.openai.com/api/docs/models/gpt-6-cyber), pricing page Cyber table |
| `zai/glm-5.3-flashx-legal` | $0.37 / $0.075 cached / $1.25, the same as FlashX | `ZAI_SYNTH_DATA`; it is not upstream | [docs.z.ai pricing](https://docs.z.ai/guides/overview/pricing), [glm-5.3-flash guide](https://docs.z.ai/guides/vlm/glm-5.3-flash) |
| `bigmodel/glm-5.3-flashx-legal` | mirrors zai (bigmodel.cn lists ¥2 / ¥7 / ¥0.57) | `BIGMODEL_SYNTH_DATA` | [bigmodel.cn pricing](https://docs.bigmodel.cn/cn/guide/start/pricing) |
| `bigmodel/glm-ocr` | mirrors `zai/glm-ocr` ($0.03 / $0.03; bigmodel.cn lists ¥0.2 / ¥0.2) | `BIGMODEL_SYNTH_DATA` | bigmodel.cn pricing |
| `dashscope/qwen3.8-omni-flash` | $0.15 / $0.47 / $0.016 implicit cache | `DASHSCOPE_ALLOWED_KEYS`; upstream already matches | [qwencloud.com/pricing/api](https://www.qwencloud.com/pricing/api) |

- **`gpt-6-cyber`**: needs *"Daybreak Red access and approval"*. The pricing page has no long-context, Batch, Flex or Fast rate, so none is stored.
- **GLM-5.3-FlashX-Legal**: the guide gives no Legal-specific specs, so its context, modalities and flags follow the page-wide GLM-5.3-Flash family specs, the same as FlashX. That is an inference. One third-party site calls it an application-only enterprise beta, but z.ai's own pages show no restriction.
- **`bigmodel/glm-ocr`**: it was excluded for having no public API price on bigmodel.cn. The page now lists ¥0.2 / ¥0.2. **`bigmodel/glm-4.5-airx` stays out**: bigmodel.cn's *GLM-4-AirX* is a different, older 8K model, so the sweep's "it is still listed" was a mix-up.
- **`qwen3.8-omni-flash`** widens the DashScope scope beyond flagship text, by decision. Context 991,808 / 131,072 is upstream's.
- 📅 `gpt-5.6-sol` promotion: the pricing page now reads *"available until November 30, 2026"*. The calendar moved from 11-21.
- **Swept and not added, by decision or by the existing rules:**
  - `gemini-omni-1.2-flash` stays deferred: it is a video model that upstream labels `chat`, and its $12 video output has no field the export carries. `gemini-omni-1.1-flash` stays out with it.
  - OpenAI `gpt-4o-transcribe-diarize`, `gpt-realtime-2`, `gpt-realtime-1.5` and `gpt-audio-1.5` are back on the pricing page but stay excluded.
  - BytePlus Seedream images are on hold: the API IDs disagree between pages (`dola-seedream-…` vs `seedream-…`).
  - No new Anthropic, Volcengine/BytePlus video, Kimi, DeepSeek or TypeSafe model.

### v1.16.59 (2026-11-06)
**Added GPT Image 2.6: `gpt-image-2.6-sunburst` and `gpt-image-2.6-flare`.** Exported total **194 → 196**. The pin stays at `fcef9cd`.

- ➕ Both are pre-staged in `PRESTAGED`, copied from upstream main `5085022` and checked against [the pricing page](https://developers.openai.com/api/docs/pricing) and both model pages. Per M: image $8 in / $2 cached / $30 out, text $5 in / $1.25 cached. That is the same tariff as GPT Image 2.5.
- ⚠️ **No Batch prices, unlike 2.5.** Both model pages list Batch as *"Not supported"*, and the Batch table has no 2.6 rows.
- 🔧 `supports_pdf_input` → false, because the pages say *"Input modalities: text, image"*. Upstream sets it to true, as it did for 2.5. The pinned upstream has no 2.6 keys yet, so there is no `CAPABILITY_OVERRIDES` entry; add both pairs when a pin bump brings them in, and delete the `PRESTAGED` records then.
- **Why not bump the pin:** upstream main also brings `gpt-6-cyber`, `gemini-omni-1.2-flash` (1.1 is deferred), a `gemini-3.5-flash-lite` Batch cache price change and 9 capability flags. None of those has been reviewed yet.

### v1.16.58 (2026-11-03)
**Price fixes left over from the 2026-11-02 audit.** The exported total stays at **194**. The pin is unchanged at `fcef9cd`.

- 🔴 **`gemini-3.1-flash-image` `output_cost_per_image` $0.045 → $0.067.** $0.045 is the 0.5K price; the pricing page gives *"$0.067 per 1K image"*. Every other Gemini image entry stores the 1K price, and 1K images were under-billed by about 33%. The per-token image price ($60 per M) was already right.
- 🔀 **`gemini-3.5-flash` now carries `gemini-3.6-flash`'s prices**: $1.50 / $9.00 / $0.15 → $0.75 / $3.75 / $0.075, with every tier halved accordingly. Its separate audio-input price is dropped, because 3.6 Flash publishes none. Google retired the model on 2026-10-08 and routes its requests to 3.6 Flash, so we were over-billing about 2×. `gemini-3.7-flash` gets the same rule against `gemini-3.8-flash`; their prices were already identical. This uses the new `GOOGLE_ROUTED_PRICE_SOURCES` and `apply_google_routed_prices`. Both keys stay, because Google keeps the endpoints.
- 🔧 **`gpt-4o-mini-tts` `output_cost_per_token` $10 → $12.** OpenAI publishes only text input $0.60 and audio output $12 for this model. Every output token is audio, so the generic rate now equals the audio one.
- 🔧 **Web search on `gpt-4.1`, `gpt-4.1-mini`, `gpt-4o-mini`: $25 → $10 per 1k calls.** $25 is the old *"Web search preview (non-reasoning models)"* rate; the current tool is *"$10.00 / 1k calls"* on all models. ⚠️ Not modelled: on the two mini models, the current tool also bills *"a fixed block of 8,000 input tokens per call"*.
- ➕ **Batch image output** (`output_cost_per_image_token_batches`): $15 per M for `gpt-image-2`, `gpt-image-2.5-sunburst` and `gpt-image-2.5-flare`, $16 for `gpt-image-1.5`, $4 for `gpt-image-1-mini`. Batch cached image input ($1, or $0.13 on 1-mini) has no upstream field name, so it is not stored and bills at the standard cached rate.
- ➕ **Kimi Batch API prices** from [platform.kimi.ai/docs/pricing/batch](https://platform.kimi.ai/docs/pricing/batch), which bills 60% of standard. The table was read with a headless browser, because it loads dynamically.

  | Model | Input | Output | Cached | 5m write |
  |---|---|---|---|---|
  | `kimi-k3.1-pro` | $1.20 | $6.00 | $0.12 | $1.20 |
  | `kimi-k3` | $1.80 | $9.00 | $0.18 | $1.80 |
  | `kimi-k2.7-code` | $0.57 | $2.40 | $0.114 | — |
  | `kimi-k2.6` | $0.57 | $2.40 | $0.10 | — |

  `kimi-k2.6`'s cached rate is the published $0.10, not 60% of $0.16. Batch 1h writes have no upstream field name, so they bill at the standard 1h rate. The highspeed variants do not support Batch.
- 📝 README: DeepSeek V4-Flash peak prices in the provider section corrected to $0.30 / $0.006 / $1.20. The export was already right.
- 📅 Calendar: on 2026-12-01 `gemini-2.5-pro` and `gemini-2.5-flash` start routing to `gemini-3.8-flash` / `gemini-3.5-flash-lite` and bill at their rates. Add them to `GOOGLE_ROUTED_PRICE_SOURCES` on the day, not before.

### v1.16.57 (2026-11-03)
**Upstream pin `e5db66d` → `fcef9cd` (2026-11-03), and `typesafe/jev-1.14.0` added.** Exported total **191 → 194**.

- ➕ **`typesafe/jev-1.14.0`**, "the newest Jev release", available from 2026-10-14 ([docs.typesafe.ai/models](https://docs.typesafe.ai/models)). Same tariff as 1.13: $0.042 per M input, output free. `jev-latest` and `jev-preview` now both point to 1.14.0 ("There is no preview build available right now"); their prices are unchanged. 1.13 stays, because the docs still list it as current.
- ➕ **Two OpenAI models arrived with the bump**, both checked against [the pricing page](https://developers.openai.com/api/docs/pricing):
  - `gpt-6-astra-law`: $10 / $1 cached / $50. Promotional, *"at least through December 31, 2026"*, so it is now in the time-boxed calendar.
  - `gpt-6-rosalind`: $15 / $1.50 cached / $75, 30-minute write $18.75, 12-hour write $37.50, and 2× input / 1.5× output above 272K. Trusted-access only, like the other Rosalind models.
- 🔧 **Price fixes that came from upstream.** A full price audit on 2026-11-02 had flagged all of these:
  - `gpt-6-luna` Decisions cache rates now equal the standard cache rates, as [the Decisions guide](https://developers.openai.com/api/docs/guides/decisions) says: read $0.10 → **$0.01**, write $0.10 → **$0.125**, and the >272K pair to $0.02 / $0.25.
  - `gpt-5-nano` loses its $2.50 `input_cost_per_token_priority`, which was gpt-5's Fast price. OpenAI's Fast table has no gpt-5-nano.
  - 12-hour cache-write prices (`*_above_12hr*`, 2.5× input, for every tier) on 9 GPT-6 / 5.6 models. Until now, 12-hour writes billed at the 30-minute rate, 50% under.
  - Gemini: Batch / Flex >200K tiers for `gemini-2.5-pro` and `gemini-3.1-pro-preview`, Batch image-output prices for the Nano Banana models, and Batch / Flex / Priority prices for `gemini-2.5-flash-image`.
- ➕ **Seedance per-second prices.** Upstream now publishes the 4 dated `volcengine/doubao-seedance-*` keys with `output_cost_per_second[_<res>]`. These derive from the same 46 / 51 / 26 CNY per M at 7.0 (for example 46 × 21,600 tokens/s ÷ 7 = $0.1419/s at 720p). They agree with our per-token rates, so nothing is re-priced. The aliases carry no per-second fields, because upstream does not list them. The `new-api` / `ecloud_aicc` mirrors copy the dated keys as usual. This was one of the two open questions that held the pin in v1.16.49.
- 🔁 **Capability flags from upstream.** The two Anthropic `true → false` flips were checked against Anthropic's docs, which settles the other open question from v1.16.49: `claude-opus-4-7` `supports_speed` → unset (Opus 4.7 fast mode was removed) and `claude-sonnet-4-6` `supports_assistant_prefill` → false (prefill returns 400 on the 4.6 family). Taken from upstream without a separate vendor check: `gpt-5.3-codex` reasoning effort (minimal → false, none / xhigh → true), `supports_tool_search` on the GPT-5.2+ family, `supports_computer_use` on 4 Gemini models, `supports_sampling_params: false` on 4 Gemini Flash models, and three flags on `glm-5v-turbo` (`supports_prompt_caching`, `supports_reasoning`, `supports_tool_choice`).
- 🧹 **Capability-policy cleanup for the new pin.** `moonshot/kimi-k3.1-pro` is upstream now, so only the 3 flags upstream lacks stay in its synth record (`supports_tool_choice`, `supports_max_reasoning_effort`, `supports_video_input`), and they are allowlisted in `CAPABILITY_OVERRIDES` with the K3.1 Pro quickstart as source. Redundant flags were dropped from `kimi-k3` (`supports_prompt_caching`) and `zai/glm-5v-turbo` (`supports_function_calling`, `supports_vision`). Every exported flag value is unchanged.
- 📅 **Shutdown dates from upstream**, checked against [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations): `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `o3` on 2026-12-11; `gpt-4.1`, `gpt-4.1-mini`, `gpt-4o`, `gpt-4o-mini` on 2027-01-14; `gpt-4o-mini-tts` on 2027-01-06. All are in the calendar.
- Upstream also replaced the legacy `max_tokens` with `max_output_tokens` on most records. The exported `max_output_tokens` is unchanged.

### v1.16.56 (2026-10-28)
**Added `zai/embedding-3` and `zai/embedding-2`, priced the same as bigmodel.** Exported total **189 → 191**.

- ➕ **`zai/embedding-3`** (2048 dimensions by default) and **`zai/embedding-2`** (1024): $7.14e-08 per M-token rate, Batch $3.57e-08, output free. These are bigmodel.cn's ¥0.5 and ¥0.25, converted at 7.0.
  - ⚠️ **z.ai publishes no embeddings API and no price.** Its pricing page lists none, and `docs.z.ai/llms.txt` has no Embeddings endpoint (checked 2026-10-28). The keys were added by decision so the two gateways stay aligned. **Whether `api.z.ai` actually serves them is unverified**, because no z.ai key was available. If it doesn't, calls fail upstream; nothing is mis-billed.
- 🔁 **`bigmodel/embedding-*` now mirror `zai/`**, the same as every other bigmodel SKU, so v1.16.55's bigmodel-only exemption is gone. Their values are unchanged, since the zai records carry the same tariff. `input_cost_per_token_batches` was added to `_BIGMODEL_MIRRORED_PRICE_FIELDS`. No zai model had a batch price, so no other bigmodel SKU changes.

### v1.16.55 (2026-10-28)
**Added Zhipu text embeddings: `bigmodel/embedding-3` and `bigmodel/embedding-2`.** Exported total **187 → 189**. The upstream pin is unchanged, because upstream carries neither model.

| Key | Price per M | Batch API | Dimensions | Source |
|---|---|---|---|---|
| `bigmodel/embedding-3` | ¥0.5 (≈ $7.14e-08) | ¥0.25 | 256–2048, default 2048 | [model page](https://docs.bigmodel.cn/cn/guide/models/embedding/embedding-3) |
| `bigmodel/embedding-2` | ¥0.5 | ¥0.25 | 1024 | [model page](https://docs.bigmodel.cn/cn/guide/models/embedding/embedding-2) |

- **No `zai/` keys.** docs.z.ai's pricing page lists no embedding model, so there is no z.ai price to mirror. Both carry bigmodel.cn's own CNY tariff, converted at 7.0, and are listed in `_BIGMODEL_ONLY_KEYS` so they stay out of the zai → bigmodel capability mirror.
- **Usage format.** The model page's response example carries OpenAI-shaped `usage` (`prompt_tokens`, `completion_tokens: 0`). LiteLLM's OpenAI-compatible embedding path bills that format per token, unlike the transcription gap in v1.16.52. This was **not checked with a live call**: the test key had been revoked.
- **Context.** Both models list "8K", which is not an exact token count, so `max_input_tokens` is left unset. Embedding-3 also caps each input string at 3072 tokens and each request at 64 strings.
- **Display names.** The GLM formatter now adds `GLM-` only to `glm-*` keys, so these appear as **Embedding-3** and **Embedding-2**, which is how Zhipu names them.

### v1.16.54 (2026-10-27)
**Added `gpt-6.1-terra`, and made the pre-staged table provider-agnostic.** Exported total **186 → 187**. The pin stays at `e5db66d`, so upstream's other unreviewed changes stay out.

- ➕ **`gpt-6.1-terra`**, OpenAI's "fast, efficient model for visual reasoning, precise computer use, and clear, natural writing". Checked on [its model page](https://developers.openai.com/api/docs/models/gpt-6.1-terra) and [the pricing page](https://developers.openai.com/api/docs/pricing). Prices per M:

  | Tier | Input | Cached | Cache write | Output |
  |---|---|---|---|---|
  | Standard | $1.00 | $0.05 | $1.25 (30-min retention), $2.50 (12-hour, `..._above_12hr`) | $5.00 |
  | Batch and Flex | $0.50 | $0.025 | $0.625 | $2.50 |
  | Fast (upstream's `_priority`) | $2.00 | $0.10 | $2.50 | $10.00 |

  Prompts over 272K tokens bill 2× input and cache and 1.5× output, and regional processing adds 10%. The model supports reasoning effort `none` / `low` / `medium` / `high` / `xhigh` / `max`, takes text and image input, and does function calling, structured outputs, web search, tool search and computer use. `max_input_tokens` is the **1,050,000** context window, set in `OPENAI_SYNTH_DATA`; upstream stores 922,000. The export is identical to a regeneration against upstream main `c905cd0`.
- ♻️ **`GOOGLE_PRESTAGED` → `PRESTAGED`.** It now runs as its own first pipeline step, `apply_prestaged`, and holds Argon and Terra. Records are injected only when the pinned upstream lacks the key, and the provider overlays apply on top. Argon's export is unchanged.

### v1.16.53 (2026-10-26)
**`zai/glm-asr-2512` added; both GLM-ASR-2512 keys now use z.ai pricing.** Exported total **185 → 186**.

- ➕ **`zai/glm-asr-2512`**: $3.00 per M input tokens, output free, with a per-second fallback of $4e-05 (z.ai's "$0.0024/minute").
  - ⚠️ **$3.00 is an inference, not the printed number.** [z.ai pricing](https://docs.z.ai/guides/overview/pricing) reads *"$0.03 / MTok (equivalent to approximately $0.0024/minute)"*, and those two halves are 100× apart. At the measured usage rate (≈ 62 tokens per request + 12.5 tokens per second, the same on api.z.ai and open.bigmodel.cn), $0.0024/min works out to about $3 per M, close to bigmodel.cn's ¥16 (≈ $2.29). So "$0.03" is read as a dropped digit; storing it as printed would under-bill by about 99%. **Confirm with z.ai.**
  - The international endpoint `api.z.ai` returns the same `usage` as open.bigmodel.cn (153 prompt tokens for the same 7.33 s clip).
- 🔁 **`bigmodel/glm-asr-2512` now mirrors `zai/`**, following the convention every other bigmodel SKU has used since v1.9.0. It no longer has its own CNY price: per token goes from $2.2857e-06 to **$3e-06**, and the per-second fallback from $2.857e-05 to **$4e-05**. `input_cost_per_second` was added to `_BIGMODEL_MIRRORED_PRICE_FIELDS`, and the v1.16.52 bigmodel-only exemption was removed.
- The usage gap from v1.16.52 still applies to both keys: where Zhipu's `usage` is dropped, billing falls back to the per-second rate.

### v1.16.52 (2026-10-26)
**Added Zhipu speech recognition: `bigmodel/glm-asr-2512`.** Exported total **184 → 185**. The pin is unchanged, since upstream does not carry it. The older `glm-asr` (¥0.06/min, returns `segments` and no `usage`) was deliberately left out.

- 💲 **Price, from [docs.bigmodel.cn pricing](https://docs.bigmodel.cn/cn/guide/start/pricing).** The page says *"输入：16 元/百万 Tokens（约 0.0002 元/秒）；输出：不计费"*. Converted at the 7.0 policy rate, that gives:

  | Field | Value | Role |
  |---|---|---|
  | `input_cost_per_token` | $2.2857e-06 | The real tariff |
  | `output_cost_per_token` | 0 | Output is free |
  | `input_cost_per_second` | $2.857e-05 | Fallback when no usage is reported, so a request is never billed $0 |

- 🔬 **Measured on 2026-10-26 against open.bigmodel.cn:**
  - Sync responses carry a top-level `usage` with `prompt_tokens` and `completion_tokens`, even though the API reference's response schema omits it.
  - Streaming responses put `usage` on the final `transcript.text.done` event.
  - `prompt_tokens` ≈ **62 per request + 12.5 per second** of audio, across four clips from 0.5 to 26.6 s. The vendor's "≈ ¥0.0002/s" covers only the per-second part, so the per-second fallback under-bills: by about 14% on a 30 s clip, and by more on shorter ones.
- ⚠️ **Usage gap.** A transcription response path that keeps only OpenAI-shaped usage drops Zhipu's `prompt_tokens`, so billing falls back to the per-second rate (under-billing), or to **$0** without that fallback. Exact billing needs the caller to keep this usage.
- 🚫 **No `zai/` key.** z.ai lists "$0.03 / MTok (≈ $0.0024/minute)", and those two figures disagree with each other by about 75×.
- The model is a bigmodel-only SKU (`_BIGMODEL_ONLY_KEYS`), so it is excluded from the zai → bigmodel capability mirror. `ASR` was added to the GLM name overrides, giving the display name `GLM-ASR-2512`. Limits: wav/mp3, ≤ 25 MB, ≤ 30 s per request.

### v1.16.51 (2026-10-26)
**Removed four OpenAI models that shut down on 2026-10-23.** Exported total **188 → 184**. Source: [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations), "2026-04-22: Legacy GPT model snapshots": *"Access to these models was shut down on October 23, 2026."*

| Removed | OpenAI's substitute |
|---|---|
| `gpt-4.1-nano` | `gpt-5.6-luna` |
| `gpt-image-1` | `gpt-image-2.5-sunburst` or `gpt-image-2.5-flare` |
| `o3-mini` | `gpt-5.6-sol` |
| `o4-mini` | `gpt-5.6-terra` |

- They are excluded by **exact key** in `EXCLUDE_MODEL_KEYS`, next to the earlier `*-chat-latest` shutdowns. `gpt-image-1-mini` is **not** in this batch (it shuts down 2026-12-01) and stays.
- Their row is gone from the shutdown calendar. Any deployment still pointing at these four keys is already failing upstream and should move to a substitute.

### v1.16.50 (2026-10-26)
**Kimi K3.1 Pro, and K3 cache writes are now priced.** Exported total **186 → 188**. The upstream pin is unchanged (upstream has neither change). Source: [platform.kimi.ai/docs/pricing/chat](https://platform.kimi.ai/docs/pricing/chat), read 2026-10-26.

- ➕ **`moonshot/kimi-k3.1-pro`**: $2.00 in / $10.00 out per M, cache-hit $0.20, cache writes $2.00 (5m) / $4.00 (1h), 1M context. Capabilities are from [its quickstart](https://platform.kimi.ai/docs/guide/kimi-k3-1-pro-quickstart): thinking is always on, `reasoning_effort` low / high / max (default max), image and video input, `json_schema` structured output, `tool_choice`, and up to 1,048,576 output tokens (default 131,072). Web search is not flagged, because Kimi calls it "not recommended for production workflows in the near term".
- ➕ **`moonshot/kimi-k3.1-pro-highspeed`**: $4.00 / $20.00, writes $4.00 / $8.00. **Cache-hit stays at $0.20**, the same as K3.1 Pro rather than double. Its capability flags are mirrored from K3.1 Pro.
- 💲 **`moonshot/kimi-k3` gains cache-write prices of $3.00 (5m) and $6.00 (1h)** as `cache_creation_input_token_cost` and `..._above_1hr`. This closes the "KNOWN GAP" noted on 2026-09-30. Upstream carries neither field.
- ⚠️ **Gateway gap, not fixed here.** Kimi's Chat Completions reports cache writes in `usage.prompt_tokens_details.cache_write_tokens` ([context caching guide](https://platform.kimi.ai/docs/guide/context-caching)), and a caller that does not parse that field leaves write tokens in `prompt_tokens` and are billed as ordinary input:
  - **5m writes** come out exact, because the 5m write price equals the input price on all three K3 models.
  - **1h writes** are billed at half price. This only happens when a client sends `prompt_cache_options.ttl: "1h"`.
- 📅 **Kimi's K2 series retires by the end of December 2026**, and new Kimi accounts lose access from 2026-10-31. It is in the shutdown calendar; no model was removed.

### v1.16.49 (2026-10-23)
**Added Gemini 4 Argon, and only that.** Exported total **185 → 186**. The upstream pin stays at `e5db66d`, because upstream main also carries Seedance per-second prices and two `true → false` capability flips that still need checking against the vendors.

- ➕ **`gemini/gemini-4-argon`**, Google's new flagship reasoning model. Prices per M, each checked on [the pricing page](https://ai.google.dev/gemini-api/docs/pricing):

  | Tier | Input | Output (incl. thinking) | Cache read |
  |---|---|---|---|
  | Standard | $2.00 | $10.00 | $0.10 |
  | Batch and Flex | $1.00 | $5.00 | $0.05 |
  | Priority | $3.60 | $18.00 | $0.18 |

  Search and Maps grounding cost $14 per 1K. Capabilities match [the model page](https://ai.google.dev/gemini-api/docs/models/gemini-4-argon): text, image, video, audio and PDF in; text out; thinking at low, medium and high only (no minimal); implicit caching only. The context window is 1,048,576 tokens, and so is `max_output_tokens`, the long-decode ceiling. The default output limit is 65,536.
- ⏳ **All of Argon's prices double on 2026-12-01.** Today's rate is stored, per the dated-price rule, and the calendar has an entry.
- 🛡️ **New `GOOGLE_PRESTAGED` table.** It holds records that are injected **only when the pinned upstream lacks the key**, and its first entry is upstream's own Argon record, copied from main `159b5b2`. The export is byte-identical to what a regeneration against that commit produces. `GOOGLE_SYNTH_DATA` overlays upstream instead, so a price written into it would outlive the December increase once a pin bump brought Argon in. A test makes sure upstream always wins over a pre-staged record.

### v1.16.48 (2026-10-13)
**Decisions support: TypeSafe Jev joins as a new provider and model type, and `gpt-6-luna` gains Decisions pricing.** Exported total **182 → 185**. Upstream pin → `BerriAI/litellm@e5db66d` (2026-10-13); the only upstream drift was gpt-6-luna's 8 `_decisions` fields.

- ➕ **New provider `typesafe`**, with `typesafe/jev-1.13.0`, `jev-latest` and `jev-preview` (both aliases point to 1.13.0 today). $0.042 per M input tokens, output free, matching [docs.typesafe.ai/models](https://docs.typesafe.ai/models). Display names follow the docs: `Jev 1.13`, `Jev Latest`, `Jev Preview`. The 64k request limit is not stored, because the docs give "64k" and no exact token count.
- 🆕 **New model type `decision`** (`mode: evaluation`). Chosen over reusing `language` because decision models return no text. ⚠️ **Consumers must accept `type: "decision"` before they import this export.**
- 💲 **`gpt-6-luna` Decisions pricing** from upstream: `*_decisions` fields at $0.10 per M input (cached input charged at the same rate, cache writes too), output $0, and 2× above 272K. This matches OpenAI's [Decisions guide](https://developers.openai.com/api/docs/guides/decisions): "input costs $0.10 per 1M tokens … no cache-read, cache-write, or output-token charges", with long-context multipliers applied. LiteLLM upstream bills from these fields since `7dc7f10`. Our fork does not read them yet; it gets the same result by rewriting Decisions usage to input-only at luna's chat input rate, which only works while both rates are $0.10.
- 🔌 **`/v1/decisions` and `/v1/systemone` on all four decision models** through the new `GATEWAY_ENDPOINTS` overlay (`apply_gateway_endpoints`). It adds to upstream's list rather than replacing it, so an endpoint upstream adds later still comes through.
- 🐛 **Two filters fixed so decision models get through.** The zero-price check required a non-zero output price for every mode except embedding, which dropped Jev (output is free). `evaluation` is now treated as input-only too. The global `-latest` / `-preview` exclusion also caught Jev's documented aliases; a `^typesafe/` include pattern now leaves scope to the whitelist, the same approach Seedream uses.

### v1.16.47 (2026-10-10)
**Upstream sync to `BerriAI/litellm@729b02d` (2026-10-10).** Exported total **180 → 182**. Every drift item was checked against the vendor before the pin was bumped.

- ➕ **Added `gpt-rosalind-discovery` and `gpt-rosalind-research`** — $5 in / $0.50 cached / $25 out per M, from the pricing page's Specialized models table ("Access is limited to approved internal research through the trusted-access program"). `gpt-rosalind-research` had been excluded since 2026-09 because it was not on the pricing page; its exclusion comment said to promote it once it was, and now it is. Neither has a model page, so no context window is set (upstream sets none).
- 💲 **`gpt-6.1-sol` gains Ultrafast prices** — $12 in / $0.60 cached / $15 cache write / $60 out, matching [the pricing page](https://developers.openai.com/api/docs/pricing) exactly; >272K is 2× in, cached and cache write, 1.5× out, the same ratio as its Standard / Flex / Priority tiers. Closes the "wait for upstream" note from v1.16.42 for this model.
- 🧹 **`claude-sonnet-4-5` (+ dated): `*_above_200k_tokens*` prices removed** (9 fields each). Anthropic retired the 1M-context beta for Sonnet 4.5: ["Other Claude models, including Claude Sonnet 4.5 (deprecated), have a 200k-token context window"](https://platform.claude.com/docs/en/build-with-claude/context-windows). The tier is unreachable; `max_input_tokens` was already 200000 here.
- ✅ **`supports_web_search` → true on 16 Claude ids.** Upstream added it to 11, sourced from Anthropic's Models API (`capabilities.server_tools.web_search.supported`), which the [web search tool page](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) names as the per-model source of truth. The API lists one id per alias / snapshot pair, so upstream left the other half unflagged — `claude-haiku-4-5`, `claude-sonnet-4-5`, `claude-opus-4-5`, `claude-opus-4-6-20260205`, `claude-opus-4-7-20260416`. Five new `CAPABILITY_MIRRORS` entries fix that, plus a test that every exported alias matches its snapshot. Not added: `claude-mythos-5` / `-5-1` (no Models API evidence either way).
- 📅 `gemini/gemini-2.5-flash-image` `deprecation_date` 2026-10-02 → 2027-03-15 (already in the v1.16.46 calendar).

### v1.16.46 (2026-10-08)
**Upstream sync to `BerriAI/litellm@057034d` (2026-10-08).** Exported total **176 → 180**. Every drift item was checked against the vendor before the pin was bumped; the one conflict is overridden locally.

- ➕ **Added `claude-haiku-5-5`** — tiered at 100K input tokens: ≤100K $0.10 in / $0.50 out / $0.125 5m write / $0.20 1h write / $0.01 cache read; >100K $0.50 / $2.50 / $0.625 / $1.00 / $0.05; batch half of each. Forced tool use, `xhigh` / `max` effort and compaction confirmed on [the pricing](https://platform.claude.com/docs/en/about-claude/pricing) and model pages.
- ➕ **Added `gemini/gemini-nano-banana-2.1`** — $1.50 in / $7.50 text out / $30 per M image-output tokens, 131,072 in / 32,768 out, PDF input supported ([pricing](https://ai.google.dev/gemini-api/docs/pricing)).
- ➕ **Added Seedream 5.0 Flash** (`volcengine/doubao-seedream-5-0-flash` + `-260915`) — ¥0.12 per image flat, stored as `output_cost_per_image` = 0.12 / 7.0 USD. Single-price, so the bare key is the whole price.
- 🔴 **`claude-sonnet-5-5` cache read $0.20 → $0.10 per M** (batch $0.10 → $0.05). We were over-billing cache hits 2×; Anthropic's pricing table says $0.10.
- 🔴 **`claude-opus-5-5` gains `us: 1.1`** in `provider_specific_entry` — US-only inference carries Anthropic's 1.1× multiplier for Claude 4.6 and later. US-geo requests were under-billed 10%.
- 💲 **11 added prices**, each a rule of the vendor's tier rather than a new number: OpenAI batch = 0.5× standard on `gpt-image-2.5-sunburst` / `-flare` (text, image and cached input); Gemini batch image output = 0.5× on `3-pro-image` / `3.1-flash-image`; Gemini priority audio input = 1.8× on `2.5-flash` / `2.5-flash-lite` / `3.1-flash-lite`.
- ⏳ **Deprecation dates now carried** (all vendor-confirmed): `claude-sonnet-4-5` (+ dated) 2026-11-30; `tts-1` / `tts-1-hd` 2027-01-06; `gpt-5.1`, `gpt-5.3-codex`, `gpt-5.4-nano` 2027-04-01. Calendar updated.
- 🛡️ **Override: `gemini/gemini-3.1-flash-image` `deprecation_date` → none.** Upstream set 2026-10-29; Google's changelog (2026-10-06) deprecates it with **no shutdown date announced**. The drift report shows this key as `null → null` because the key is now present with a null value — expected.
- 🐛 **Name formatter: named Gemini families.** `gemini-nano-banana-2.1` rendered as `Gemini nano Banana 2.1`, because the formatter treated the first word as the version slot. Families that lead with a word are now title-cased (`Gemini Nano Banana 2.1`). None of the 176 existing names changed; regression test added.
- ✅ `gemini/gemini-2.5-pro` gains `supports_url_context` (Google: URL context "Supported").
- 📝 Endpoint metadata from upstream: the four Gemini image SKUs list `/v1/images/generations` and `/v1/images/edits` instead of `/v1/completions` and `/v1/batch`; `gpt-6-luna` gains `/v1/decisions`. `claude-sonnet-5-5`'s `source` now points to the pricing page.

### v1.16.45 (2026-09-30)
**Review follow-ups to v1.16.44.** A second pass looking for faults rather than confirmation found three real defects in that release and two overclaims in its notes. Exported total stays **176**; the export changes in exactly three flags.

#### Corrections to what v1.16.44 claimed
- 🔴 **"CI proves the export reproduces from the rules" was not true.** The consistency check compared only `supports_*` and `*cost*` fields, so a hand edit to anything else passed. Demonstrated by tampering: `type` → `video` (which decides the consumer-side model type and would drop image pricing), `friendly_name`, `max_output_tokens`, `raw_data.max_input_tokens` — all four came back "No drift". `drift_report.py` gains an **`other-changed`** category covering every remaining `raw_data` field and every top-level export field (as `top:<field>`); all four are now caught and fail CI.
- 🔴 **"Every price change is called out separately" was not true.** Billing fields with no "cost" in their name were classified as nothing at all, so v1.16.44's price table **omitted four billing changes** the sync did make. They are now classified as prices (`off_peak_pricing`, `provider_specific_entry`, `*_multiplier`), and were reviewed against the vendors here:

  | Change the sync made | Models | Verdict |
  |---|---|---|
  | `off_peak_pricing` **added** — half-price rates with UTC windows | all four `deepseek/*` | **Correct, and a price cut for off-peak traffic.** Off-peak is Mon–Fri outside `01:00–04:00` / `06:00–10:00` UTC plus weekends; rates exactly half of peak (pro $0.66 / $1.98 / $0.022, flash $0.15 / $0.60 / $0.003). [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing) |
  | `provider_specific_entry` loses `"fast": 6.0` | claude-opus-4-6, -4-7 (+ dated) | Correct — fast mode is Opus 5.5 / 5 / 4.8 only, "not available on Claude Opus 4.7" |
  | `provider_specific_entry` gains `"us": 1.1` | claude-sonnet-4-6 | Correct — "For Claude 4.6 and later models, using `inference_geo: "us"` applies a 1.1x pricing multiplier." Previously US-geo requests were billed 10% light |

- 🟡 **"Every `supports_*` flag is vendor-verified" overstated it.** Verified were the flags that changed in the sync and every flag on a pre-staged entry; flags upstream and the export already agreed on were not all re-checked. The [Capability flags](#capability-flags) section now says exactly that.

#### Capability fixes (3 flags)
| Change | Model | Vendor source (2026-09-30) |
|---|---|---|
| `supports_prompt_caching` true → **false** | gemini-2.5-flash-image | [model page](https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash-image): "Caching: Not supported" |
| `supports_pdf_input` true → **false** | gemini-2.5-flash-image | same page: "Inputs: Image and Text" |
| `supports_max_reasoning_effort` → **true** | moonshot/kimi-k3 | [K3 quickstart](https://platform.kimi.ai/docs/guide/kimi-k3-quickstart): "Reasoning effort supports `low`, `high`, and `max` (default `max`)" — without the flag LiteLLM would reject the vendor's own default |

The two Gemini `true`s were wrong **upstream and in the export alike**, so no diff could surface them; they were found by re-reading the vendor's capability table against every existing `true` for the models checked in v1.16.44. That is the limit of any drift tool, now documented in `drift_report.py` and the README.

#### Also checked and found correct
GPT-6 effort flags (Astra and 6.1 Sol: no `none` / `minimal`; Sol and Luna: `none` supported — matches the [model guidance](https://developers.openai.com/api/docs/guides/latest-model)); Kimi K3 `reasoning_effort_levels`; `default_reasoning_effort: "none"` on GPT-5.1–5.4; `deprecation_date` additions on whisper-1 / gpt-4o-mini-transcribe (the 2027-02-26 shutdown).

#### Hardening
- Tests: 25 → **29**, each new one mutation-checked — top-level / non-price edits are `other-changed`; billing fields without "cost" are prices; every `apply_*` classmethod is wired into `SYNTH_PIPELINE` exactly once (an unwired overlay is a silent no-op); the three stale `true`s stay fixed; a mirror target cannot be exported without its source.
- An orphaned comment in `qwen3.7-plus` (describing a field removed in v1.16.44) rewritten.

#### New known gap
⚠️ **DeepSeek now bills Chinese public holidays off-peak "in full"** (page updated 2026-09-30). `off_peak_pricing` has no holiday calendar, so holiday traffic in the weekday peak windows is billed at peak — **over**-billed 2×, never under-billed. First occurrence: **2026-10-01 → 10-07**. Added to the [calendar](#price-and-lifecycle-calendar).

`gpt-5-mini`, `gpt-5-nano` and `gpt-5.3-codex` keep upstream's `supports_minimal_reasoning_effort: true`: their model pages state no effort levels, so the vendor neither confirms nor contradicts it.

### v1.16.44 (2026-09-30)
**Capability flags become vendor-verified and policy-enforced; first full upstream sync since 2026-08-26.** Exported total stays **176**; no model added or removed. The export was regenerated in full (not appended to) at upstream `BerriAI/litellm@d098b02`, and CI now proves it reproduces from the rules.

#### Why
Downstream consumers are about to forward `supports_*` flags into LiteLLM deployments, forwarding only `true`s. Until now this repo verified prices carefully but treated capabilities as pass-through baggage — and every PR since 2026-08-26 only appended entries, so existing ones were frozen at the state they had when first added. See [Capability flags](#capability-flags). (The ten stale `true`s that posed a live-400 risk were removed first, in v1.16.43.)

#### New machinery
- **Pinned upstream snapshot** — `ModelSyncRules.UPSTREAM_PIN`. `filter_models.py` now reads it by default (`--url` also accepts a local file), so regeneration is reproducible. Bumping the pin is the upstream sync; the export's `source` metadata is unchanged.
- **`CAPABILITY_OVERRIDES`** — the allowlist of deliberate `supports_*` overrides on upstream keys, each with a vendor URL. 21 entries.
- **`capability_check.py`** — fails on `redundant` / `unlisted-override` / `orphan-override`. Found 92 violations in the pre-existing synth tables (69 redundant, 23 unlisted); all resolved below.
- **`CAPABILITY_MIRRORS`** + `apply_capability_mirrors` — `bigmodel/*` and `kimi-k2.7-code-highspeed` derive their flags from their source model instead of hand-writing copies.
- **`drift_report.py`** — report-only drift classifier. **`tests/`** — 25 pytest tests, each mutation-checked to fail when its behaviour breaks. **CI** — PR checks against the pin, plus a daily report-only drift job.
- Synth-chain edit: pipeline gains `apply_capability_mirrors` after all vendor synths.

#### Overlays retired because upstream caught up (no output change)
Whole entries: `claude-opus-5`, `claude-mythos-5`, `claude-mythos-5-1` (25–26 fields each, all identical upstream), `dashscope/qwen3.8-flash`, `zai/glm-5.1`, `gpt-5.1`, `gpt-5.2`, `gpt-5.4`, `gpt-5.4-mini`, `gpt-5.4-nano`, `gpt-5.5`, `gpt-4o-mini-tts`, `gpt-image-1`, `gpt-image-1-mini`, and `gemini/gemini-3.1-flash-lite-image`'s old function-calling override. Plus every remaining field equal to upstream across the synth tables — 271 in all. Notably, **upstream adopted `cache_read_input_image_token_cost`**, the key this repo invented in v1.16.28 for the gpt-image family's separate cached-image rate, with identical values.

#### Capability changes — each checked against the vendor
Upstream values accepted after verification:

| Change | Models | Vendor source |
|---|---|---|
| `supports_anthropic_compaction` → true | Fable 5 / 5.1, Mythos 5 / 5.1, Opus 4.6 / 4.7 / 4.8 / 5, Sonnet 4.6 / 5 (+ dated) | [compaction compatibility](https://platform.claude.com/docs/en/build-with-claude/compaction-on-demand): "Fable 5 and 5.1 · Mythos 5, 5.1 · Opus 4.6, 4.7, 4.8, 5, and 5.5 · Sonnet 4.6, 5, and 5.5" — exact match, and correctly absent on Opus 4.5 / Sonnet 4.5 / Haiku |
| `supports_thinking_cache_preservation` → true | Opus 4.5 / 4.6 / 4.7 / 4.8 / 5, Sonnet 4.6 / 5 (+ dated) | [context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing): "Keep all prior thinking — Opus 4.5 and later, Sonnet 4.6 and later" |
| `supports_fast_mode` → true | Opus 4.8, Opus 5 | [fast mode](https://platform.claude.com/docs/en/build-with-claude/fast-mode): "Claude Opus 5.5, Claude Opus 5, Claude Opus 4.8"; "not available on Claude Opus 4.7" |
| `supports_forced_tool_use` → false; `mid_conversation_system`, `native_structured_output` → true | Mythos 5.1 | [define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools): "Opus 5.5, Sonnet 5.5, Fable 5.1, and Mythos 5.1 — any and tool return a 400 error"; flags match its twin Fable 5.1 |
| `supports_reasoning` false → true | gemini-3-pro-image, 3.1-flash-image, 3.1-flash-lite-image | model pages: "Thinking: Supported" |
| `supports_pdf_input` → true | gemini-3.1-flash-image, 3.1-flash-lite-image | model pages: "Inputs: Text, Image, Video, and PDF" |
| `supports_audio_input` → true | gemini-2.5-flash, 2.5-flash-lite, 3-flash-preview, embedding-2 | model pages list audio input; pricing lists audio rates |
| `supports_vision` → true | gemini-embedding-2 | model page: "Text, image, video, audio, PDF" |
| `supports_audio_input` → false | gemini-2.5-flash-image | model page: "Image and Text" |
| `supports_minimal_reasoning_effort` → false | gemini-3.7-flash, 3.8-flash | model pages: "Thinking: Supported (low, medium, high)" |
| `supports_web_search` → false | gemini-3.1-flash-lite-image | model page: "Search grounding: Not supported" |
| `supports_video_input` → true | qwen3.8-flash; kimi-k2.7-code (+ highspeed by mirror) | qwencloud card "Video Understanding"; Kimi: "supports text, image, and video input" |
| `supports_web_search` → true | qwen3.8-flash | [Alibaba web search](https://www.alibabacloud.com/help/en/model-studio/web-search): "Qwen3.8 series: … qwen3.8-flash …" |
| `supports_response_schema` → true | qwen3.8-flash | [structured output](https://www.alibabacloud.com/help/en/model-studio/qwen-structured-output), JSON Schema tab |

Vendor contradicts upstream — overridden, allowlisted:

| Override | Models | Vendor source |
|---|---|---|
| `supports_pdf_input` → **false** | gpt-image-2, gpt-image-1.5, gpt-image-2.5-sunburst, gpt-image-2.5-flare | every gpt-image model page: "Input modalities: text, image". ⚠️ gpt-image-2 / -1.5 **were already `true` in the export** — a stale `true` not on the original work list |
| `supports_minimal_reasoning_effort` → true | gemini-3.1-flash-lite-image | [model page](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite-image): "Thinking: Supported (minimal and high)" |
| `supports_max_reasoning_effort` → true | zai/glm-5.2, 5.3, 5.3-flash | [z.ai thinking](https://docs.z.ai/guides/capabilities/thinking): reasoning_effort "only supported by GLM-5.2 and above" |
| `supports_low_reasoning_effort` → true | zai/glm-5.3, 5.3-flash | same page: `low` "only supported by GLM-5.3 and GLM-5.3-FLASH" |
| `supports_reasoning`, `supports_prompt_caching` → true | zai/glm-4.5, 4.5-x, 4.5-air, 4.5-airx, 4.5v | [glm-4.5 guide](https://docs.z.ai/guides/llm/glm-4.5): Thinking, Context Caching; overview maps the variants to that guide; 4.5V "use forced thinking"; cached-input prices published |
| `supports_prompt_caching` → true | moonshot/kimi-k3 | [K3 pricing](https://platform.kimi.ai/docs/pricing/chat-k3): "automatically caches repeated request prefixes" |

Pre-staged entries audited (they have no upstream to fall back on):
- **zai/glm-4.6v, 4.6v-flashx, 4.7-flashx, 5.3-flashx** — reasoning, function calling, tool choice, prompt caching set per their parent guide (z.ai's overview maps each variant to it); 5.3-flashx also gets max effort ("GLM-5.2 and above") but not low (named only for 5.3 / 5.3-FLASH).
- **supports_response_schema is deliberately absent on every GLM model**: z.ai's structured output is `{"type": "json_object"}` only; its "Schema Validation" tab validates client-side. Upstream agrees.
- `supports_tool_choice` is set for GLM because z.ai documents the parameter — but note it "only supports `auto`".
- **dashscope/qwen3.7-flash** — `supports_response_schema` true (JSON Schema tab); **qwen3.8-2.4t-a95b** left without it (the open-source build appears only on the JSON Object tab).
- **bigmodel/*** (14) — flags now derived from `zai/*` by mirror; **kimi-k2.7-code-highspeed** from `kimi-k2.7-code`.
- zai/glm-5-turbo, 5v-turbo, glm-ocr — left as they were (the first two are off the vendor site and were declined for audit on 2026-09-04; OCR is a layout-parsing tool, not a chat model).

Removed, no vendor basis or no effect:
- `supports_service_tier` on 8 GPT-5.x models — upstream never set it, no LiteLLM code reads it (schema-only), never verified per model.
- `supports_system_messages` / `_native_streaming` / `_parallel_function_calling` on Kimi — not in the minimum set, upstream never set them, and LiteLLM reads them only in OpenAI o-series / Azure / Vertex code, never for moonshot.
- Placeholder `supports_json_mode: false` (28 models) and `supports_vision: false` on text-only GLMs (9) — false/absent are equivalent to every reader. **Verified: no top-level export field changed as a result.**

#### Price changes — affect billing downstream
| Model | Change | Verdict |
|---|---|---|
| `gemini/gemini-2.5-pro` priority tier | input $1.25→**$2.25**, >200k $2.50→**$4.50**; output $10→**$18**, >200k $15→**$27** | **Correct and an increase.** The old values were the *Standard* rates, so priority requests were billed ~44% light. [Pricing page](https://ai.google.dev/gemini-api/docs/pricing), Priority tab: $2.25 / $4.50 / $18 / $27, cache $0.225 / $0.45 |
| `gemini/gemini-embedding-2` | `input_cost_per_image` / `_audio_per_second` / `_video_per_second` removed; `input_cost_per_{image,audio,video}_token` $0.45 / $6.50 / $12.00 per M added | **Unit change, not a price change.** Google's primary unit is per 1M tokens; the per-image/second figures are its parenthetical equivalents. The old video field was also mislabelled — Google says "$0.00079 per **frame**", not per second |
| `gpt-realtime`, `-2.1`, `-2.1-mini` | `input_cost_per_image` removed; `input_cost_per_image_token` $5 / $5 / $0.80 per M and `cache_read_input_image_token_cost` added | **Unit fix.** The vendor quotes image input per 1M tokens; the old per-image field misread "$5.00" as $0.000005 per image |
| `gpt-image-2` | `output_cost_per_token` ($10 text output) removed | Correct: OpenAI states GPT Image 2.5 "token rates match GPT Image 2" and "text output is not billed" |
| `o4-mini` flex cached input | $0.1375 → $0.138 | Upstream rounding, +0.36%. Accepted: the model shuts down 2026-10-23 |
| `gpt-live-1`, `gpt-live-transcribe`, `gpt-realtime-translate`, `gpt-realtime-whisper` | per-second rates differ at the 13th significant digit | Float noise |
| **277 prices added** | mostly `*_batches` (Claude 84, OpenAI, Google), plus flex / priority / Ultrafast tiers, Maps grounding, cached-audio rates | Rule-checked: 175 batch rates = 50% of standard; the 9 exceptions are Google cache (no batch discount) and OpenAI-published figures. OpenAI flex = 0.5×, priority = 2× throughout. `gpt-6-astra` Ultrafast $60 / $6 / $75 / $300 (>272k $120 / $12 / $150 / $450) and gemini-2.5-flash priority $0.54 / $4.50 spot-checked against the pricing pages. Maps grounding $25 / 1K (2.5) and $14 / 1K (3.x) match |

#### Non-price, non-capability corrections from the sync
- `claude-sonnet-4-5` (+ dated): upstream regressed its context to 1M; **kept at 200,000** by overlay. [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows): "Other Claude models, including Claude Sonnet 4.5, have a 200k-token context window." All 20 Claude context windows now match that page.
- Accepted from upstream after checking model pages: Gemini 2.5 max output 65,535 → 65,536; gemini-2.5-flash-image input 32,768 → 65,536 (the old value was its *output* limit); gemini-3.1-flash-image input 65,536 → 131,072.

#### Known gaps, recorded not fixed
- ⚠️ **Kimi K3 now bills cache writes** — $3.00 (5-min TTL) and $6.00 (1-hour) per M — and neither upstream nor this repo carries `cache_creation_input_token_cost` for it. Needs investigation of how Kimi reports write tokens; separate change.
- Upstream sets `supports_thinking_cache_preservation` on Opus 4.5+ / Sonnet 4.6+ but not Fable 5 / Mythos 5, which Anthropic lists under "keep all prior thinking — all models". Not overridden: upstream does not define the flag's semantics and nothing in LiteLLM reads it yet.
- Alibaba documents web search for more Qwen models than upstream flags, subject to "must be called through the multimodal API". Not extended until that path is confirmed for LiteLLM's dashscope route.

### v1.16.43 (2026-09-30)
**Capability hotfix — no price changed, no model added or removed.** Exported total stays **176**.

- 🔴 **Flipped 10 stale `supports_*: true` flags to `false`.** Downstream consumers are about to forward catalogue capability flags into LiteLLM deployments, forwarding **only `true` values**, and an explicit flag on a deployment is authoritative. A stale `true` would make LiteLLM pass a parameter the vendor rejects — a live 400. These were the only stale `true`s in the catalogue; each was confirmed against the vendor's own model page, not taken from upstream:

  | Model | Flag(s) → `false` | Vendor source (2026-09-30) |
  |---|---|---|
  | `gpt-5.1` | `supports_minimal_reasoning_effort` | [model page](https://developers.openai.com/api/docs/models/gpt-5.1): *"Reasoning.effort supports: none (default), low, medium, and high."* |
  | `gpt-5.2` | `supports_minimal_reasoning_effort` | [model page](https://developers.openai.com/api/docs/models/gpt-5.2): *"none (default), low, medium, high and xhigh."* |
  | `gpt-5.4` | `supports_minimal_reasoning_effort` | [model page](https://developers.openai.com/api/docs/models/gpt-5.4): *"none (default), low, medium, high and xhigh."* |
  | `gemini/gemini-2.5-flash-image` | `supports_function_calling`, `supports_web_search`, `supports_response_schema` | [model page](https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash-image): Function calling / Search grounding / Structured outputs — all *Not supported* |
  | `gemini/gemini-3-pro-image` | `supports_prompt_caching`, `supports_response_schema` | [model page](https://ai.google.dev/gemini-api/docs/models/gemini-3-pro-image): Caching / Structured outputs — both *Not supported* |
  | `gemini/gemini-3.1-flash-image` | `supports_prompt_caching`, `supports_response_schema` | [model page](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-image): Caching / Structured outputs — both *Not supported* |

  `minimal` was a GPT-5-only effort level; GPT-5.1 replaced it with `none`, and `gpt-5`'s own page still lists *"minimal, low, medium, and high"*, so `gpt-5` correctly keeps it.
- **Root cause: entries are frozen at the state they had when first added.** The generator already emits the correct values — upstream fixed these, and no synth table forces them `true` — but no full regeneration has been committed since the 2026-08-26 upstream sync, so the stale values were never refreshed. The structural fix (pinned upstream snapshot, capability-overlay policy, drift report, CI) follows in the next release; this entry only removes the live risk first.
- `gemini/gemini-2.5-flash-image`'s top-level `supports_function_calling` flips with its `raw_data` value, since the top-level field is derived from it. Verified against a regeneration at upstream `BerriAI/litellm@d098b02` (2026-09-30): all six models now match the rules' output on every `supports_*` field, and no stale `true` remains anywhere in the catalogue.

### v1.16.42 (2026-09-30)
- ➕ **Added `gpt-6.1-sol`**, which supersedes `gpt-6-sol` in OpenAI's Flagship table. Exported total **175 → 176**. Every field verified against [the pricing page](https://developers.openai.com/api/docs/pricing); only the context field is overlaid, per the convention in v1.16.39.
- 💰 **Same headline rates, but cached input is HALVED** — the only price that moved:

  | | Input | Cached input | Cache write | Output |
  |---|---|---|---|---|
  | `gpt-6-sol` short / long | $2 / $4 | **$0.20 / $0.40** | $2.50 / $5 | $10 / $15 |
  | `gpt-6.1-sol` short / long | $2 / $4 | **$0.10 / $0.20** | $2.50 / $5 | $10 / $15 |

  Worth knowing for anything cache-heavy: 6.1 Sol is otherwise the same price and strictly cheaper on reads.
- ⚪ **`gpt-6-sol` is kept, but its status is weaker than the usual "off the pricing page" case.** It has dropped off the Flagship table **and** the official model index, yet carries **no shutdown announcement** on the deprecations page. Every prior keep-it call (`gpt-realtime`, `tts-1`, `whisper-1`) had a live model page backing it; this one has only the absence of a retirement notice. Additive for now — re-check it next sweep, and retire it the moment a shutdown date appears.
- 📋 **"gpt-6.1 series" is currently one model.** The official index lists exactly `gpt-6-astra`, `gpt-6-luna`, `gpt-6.1-sol` — there is no 6.1 Astra or 6.1 Luna yet.
- 🔎 **Noted, not acted on: OpenAI's pricing page gained a fifth service tier, "Ultrafast"** (Standard / Batch / Flex / Fast / Ultrafast). Upstream carries **no** `*_ultrafast` fields for any model, so there is nothing to import — adding them would mean inventing field names locally, which is exactly what caused the Seedream billing incident (v1.16.37). Wait for upstream.

### v1.16.41 (2026-09-29)
- ➕ **Added `claude-sonnet-5-5`** — Claude Sonnet 5.5 replaces Sonnet 5 in Anthropic's featured lineup. **$2 / $10** per M, cache-read **$0.20**, cache-write $2.50 (5m) / $4 (1h), 1M context / 128K output, vision. Exported total **174 → 175**.
- ✅ **Identical pricing to Sonnet 5**, and the cache-read ratio is the standard **0.1×** — no footnote exception this time, unlike Opus 5.5 (0.05×) or Fable/Mythos 5.1 (0.025×). Upstream matches the pricing page field for field, so **no overlay**. The ratio was checked rather than assumed: it is now the one thing in the Claude line that genuinely cannot be inferred from the tier (v1.16.39).
- `claude-sonnet-5` is **kept** — still on the pricing page, listed `Active` on the deprecations page, just no longer the featured Sonnet. Same call as `claude-opus-5` in v1.16.39.
- ❌ **Excluded the Gemini 3.8 TTS pair** (`gemini/gemini-3.8-flash-tts`, `gemini/gemini-3.8-flash-lite-tts`), both `mode: audio_speech` — the modality the Google scope excludes. They join `gemini-3.1-flash-tts-preview` and `gemini-2.5-flash-preview-tts`. **Fourth time running** that a new Google audio SKU has arrived without a `-preview` suffix and so needed an explicit key: transcribe pair (v1.16.22), Live pair (v1.16.36), now TTS. The `-preview` heuristic has stopped tracking how Google names things.
- 🔍 Swept every provider namespace for uncarried upstream keys. Nothing else new: the remaining gaps are all deliberate — deprecated SKUs held out by reverse-whitelists (Moonshot `moonshot-v1-*`, DeepSeek `deepseek-chat`/`v3`/`r1`), third-party rehosts under `dashscope/`, and the Doubao Seed 2.0/2.1 text family the user declined on 2026-09-04.

### v1.16.40 (2026-09-23)
Documentation only — no data or rule changed.

- 📅 **New top-level [Price and Lifecycle Calendar](#price-and-lifecycle-calendar) section.** Every date that needs a human to look at something was scattered across changelog entries, which are history, not a live list. It now sits near the top of the README, split by what the date actually means.
- 🔴 **Correction: v1.16.32 reported the Claude entries as having shutdown dates. They do not.** [Anthropic's deprecations page](https://platform.claude.com/docs/en/about-claude/model-deprecations) lists **every** model this catalogue carries as **`Active`**, with a *"Not sooner than &lt;date&gt;"* column — that is a **guaranteed-availability floor**, the opposite of a retirement notice. `claude-sonnet-4-5-20250929` (floor 2026-09-29), `claude-haiku-4-5-20251001` (2026-10-15) and `claude-opus-4-5-20251101` (2026-11-24) are all live and not deprecated. Upstream carried those dates in `deprecation_date` and has since **removed the field from every Claude entry**, which corroborates the correction. No catalogue data was ever wrong — only the changelog's framing of it.
- ⚪ Google's dates are the same kind of thing: *"the shutdown dates listed in the table indicate the **earliest possible** dates on which a model might be retired."* OpenAI's are **not** — its tables say "Shutdown date" and the page defines it as *"no longer be accessible."* The calendar now separates **vendor-confirmed shutdowns** from **availability floors** so the two are never conflated again.
- ⏳ Added the `gpt-5.6-sol` promotional-price expiry (**2026-11-21**) — the first *price* expiry tracked here rather than a lifecycle date. Prompted by the question of whether the GPT-6 prices were discounted: **they are not** (Standard tier, list price; Batch and Flex are the discounted tiers and Fast mode is the premium one — all four are stored as separate fields). The only promotional note on OpenAI's pricing page applies to `gpt-5.6-sol`, which we *do* carry at its promo rate. When it lapses the price **rises**, so we would under-bill — the opposite direction from the GLM-5.3-Flash and qwen3.7-max episodes, same consequence.
- ⚠️ Recorded that Google's "Recommended replacement" column can name a model that is **itself already shut down** — it points `gemini-2.5-flash-image` at `gemini-3.1-flash-image-preview`, retired 2026-06-25.

### v1.16.39 (2026-09-23)
Three new flagships, two vendors. Exported total **171 → 174**; no existing entry changed.

| Key | Input | Output | Cached input | Ctx / max out |
|---|---|---|---|---|
| `gpt-6-sol` | **$2.00** | **$10.00** | $0.20 | 1,050,000 / 128K |
| `gpt-6-luna` | **$0.10** | **$0.50** | $0.01 | 1,050,000 / 128K |
| `claude-opus-5-5` | **$4.00** | **$20.00** | **$0.20** | 1,000,000 / 128K |

- **GPT-6 Sol and Luna** join `gpt-6-astra` in the Flagship table. Every field verified against [developers.openai.com/api/docs/pricing](https://developers.openai.com/api/docs/pricing) — short context *and* the >272k tier (Sol `$4 / $0.40 / $5 / $15`, Luna `$0.20 / $0.02 / $0.25 / $0.75`). Upstream carries them all correctly, so **only the context field is overlaid**.
- ⚠️ **`max_input_tokens`: OpenAI publishes two numbers and both are right for different questions** — `1,050,000 context window` and `Maximum input tokens: 922,000` (= 1,050,000 − 128,000 output). Upstream stores 922,000; this catalogue stores the **context window**, which is how the field is used for every other provider (Claude 1M, Gemini 1,048,576, DeepSeek 1,000,000 are all context windows). Seven OpenAI models already carry that overlay; these two join them. Worth revisiting deliberately some day — but as one decision across all nine, not per model. **This is not the upstream defect it resembles.**
- **Claude Opus 5.5** replaces Opus 5 in Anthropic's featured lineup — same 1M / 128K, notably cheaper ($4 / $20 against Opus 5's $5 / $25). **No overlay at all**: upstream matches the pricing page field for field.
- ✅ **Its $0.20 cache-read looked wrong and is not.** At 0.05× base input it breaks the family's usual 0.1× — but the pricing-page footnote says so explicitly: *"Cache read (hit) 0.1x base input price (0.025x on Claude Fable 5.1 and Claude Mythos 5.1; **0.05x on Claude Opus 5.5**)."* Third distinct cache ratio in the Claude line now (0.1× / 0.05× / 0.025×), so the ratio cannot be inferred from the tier — read the footnote. Cache writes check out too: $5 at 5m, $8 at 1h.
- `claude-opus-5` is **kept**: still on the pricing page, no shutdown date announced, just no longer the featured Opus.

### v1.16.38 (2026-09-18)
- ➕ **Added GLM-5.3-FlashX** as `zai/glm-5.3-flashx` and its domestic mirror `bigmodel/glm-5.3-flashx` — the higher-throughput tier of GLM-5.3-Flash, natively multimodal (图片、视频、文件、文本). **$0.37 in / $1.25 out**, cache-hit **$0.075**, 1M context. Exported total **169 → 171**.
- ✅ **List price, no promotion.** The row on [docs.z.ai](https://docs.z.ai/guides/overview/pricing) renders as three **bare** values, not the list+live price **pair** z.ai uses for a discount — so there is no revert to schedule, unlike GLM-5.3-Flash whose 50% promo lapsed on 2026-09-09 (v1.16.29). Same read-the-markup-not-the-number check as v1.16.24.
- **Pre-staged**: upstream carries no `zai/glm-5.3-flashx` (verified 2026-09-18). The `bigmodel/` twin holds **metadata only** — `apply_bigmodel_synth` copies the prices from the `zai/` sibling, so the FlashX tariff lives in exactly one place.
- ⚠️ **`max_output_tokens` 128000 is INFERRED, not published.** z.ai has no model page for FlashX (neither `guides/llm/glm-5.3-flashx` nor `guides/vlm/glm-5.3-flashx` exists), so the pricing row is the only authoritative data. 128000 is what every other GLM-5 SKU here carries, including GLM-5.3-Flash. Replace with a quote if z.ai publishes one. `max_input_tokens` 1000000 **is** published — 1M on both the z.ai table and the bigmodel 旗舰模型 table.
- 💱 The domestic bigmodel book quotes CNY (¥2 / ¥7 / ¥0.57 per M) and is **not** what is stored: `bigmodel/*` mirrors the z.ai **USD** book, as it has since v1.9.0. The two are separate tariffs, not one converted into the other.

### v1.16.37 (2026-09-18)
**No rate changed in this release.** Only key names and SKU coverage. Exported total **162 → 169**.

- 🔴 **Renamed the Seedream banded-price keys to match the cost calculator, and fixed the bare key's meaning.** v1.16.36 invented local names for the bands *and* put the **most expensive** band in `output_cost_per_image`. That combination caused a silent billing error: catalogue prices are applied downstream as custom pricing, so the calculator received three keys it does not define plus a flat override — which hits the branch where it **discards its band table**. Result: 1024×1024 billed at **2×**, ≤1.5K layer decomposition at **4×**.

  | v1.16.36 key | → | Correct key | Value (Pro) |
  |---|---|---|---|
  | `output_cost_per_image` *(was >1.5K)* | → | `output_cost_per_image_above_1_5k` | ¥0.60 / 7 |
  | `output_cost_per_image_1_5k` | → | `output_cost_per_image_1_5k_and_below` | ¥0.30 / 7 |
  | `output_cost_per_image_layered` | → | `output_cost_per_image_layer_decomposition_above_1_5k` | ¥0.30 / 7 |
  | `output_cost_per_image_1_5k_layered` | → | `output_cost_per_image_layer_decomposition_1_5k_and_below` | ¥0.15 / 7 |
  | — | → | `output_cost_per_image` **(new meaning: fallback)** | ¥0.30 / 7 |

- ⚠️ **`output_cost_per_image` is the calculator's FALLBACK, not the headline price.** It is read only when no banded key matches — for single-price SKUs that makes it the only price; for Pro the **≤1.5K** band goes there. Putting the >1.5K band in it was writing for a reader that does not exist. **Key names here are a contract, not cosmetics.**
- ➕ **Added the 7 missing SKUs** so the feed covers all 11 Seedream IDs: `doubao-seedream-4-0` (+ `-250828`, `-20260415`), `4-5` (+ `-251128`), `5-0` (+ `-260128`). Previously a consumer could not pick these at all — the model id had to be typed by hand with no price filled in.
- 🎯 **Precision raised to exact division.** `_cny_per_image_to_usd_per_image()` no longer rounds to 4 sig figs. Downstream billing stores the unrounded quotient; a rounded copy differs in the 5th digit and turns every future reconciliation into an argument. All five Pro band values and the bare key moved together.
- 🔗 `source` now carries `?lang=zh`. `supported_endpoints` added. Lite's `input_cost_per_image: 0.0` **removed** — the cost calculator does not define that key for Lite, and a 0.0 would be pushed as an override of a field it does not have.
- 🩹 Two rule fixes the new SKUs required: `contains_date_pattern()` fires on the 8-digit `-20260415` stamp but not the 6-digit ones, so an `INCLUDE_PATTERN` now stops the generic date rule from second-guessing the whitelist; and the friendly-name formatter strips both stamp widths.
- ✅ **Verified field-by-field against the downstream billing table**: all 11 keys present on both sides, identical pricing-field names, values equal within 1e-6.

### v1.16.36 (2026-09-17)
- ➕ **Added the Seedream 5.0 image pair** — the **first non-video `volcengine/` SKUs**, extending that provider's scope beyond Seedance. `doubao-seedream-5-0-pro` and `doubao-seedream-5-0-lite`, each as a dated + alias pair (4 keys, same convention as Seedance). Exported total **158 → 162**. Source: the 图片生成模型 table on [volcengine.com/docs/82379/1544106](https://www.volcengine.com/docs/82379/1544106), read 2026-09-17.
- 💱 **Billed PER IMAGE in CNY (元/张)** — a different shape from every other SKU in the catalogue, which is per-token. New `_cny_per_image_to_usd_per_image()` helper; same fixed 7.0 policy FX, same 4-sig-fig rounding, and every stored value round-trips back to the published CNY (`round(val × 7, 2)`).
- **Seedream 5.0 Pro has a 2×2 output matrix** — scene × resolution:

  | | ≤261万像素 (≤1.5K) | >261万像素 (>1.5K) |
  |---|---|---|
  | 单图生成 single | ¥0.30 → `$0.04286` | **¥0.60 → `$0.08571`** |
  | 图层拆分 layered | ¥0.15 → `$0.02143` | ¥0.30 → `$0.04286` |

  `output_cost_per_image` carries the **ceiling** (¥0.60), so a consumer that ignores the variants over-bills visibly rather than under-billing silently — same never-under-bill rule as the DeepSeek peak tariff, the BytePlus list price and the DashScope tiered flats. The three cheaper cells are exposed as `output_cost_per_image_1_5k`, `_layered` and `_1_5k_layered`, mirroring Seedance's `output_cost_per_token_1080p` family.
- ⚠️ **`input_cost_per_image` is the marginal rate.** Volcengine gives the first input image free and charges ¥0.02 from the 2nd; the schema has no volume axis, so a single-image request is over-billed by ¥0.02 (~$0.003). Seedream 5.0 Lite's input is free outright (`0.0`).
- 🔴 **Latent bug fixed: `PRICE_FIELDS_BY_MODE["image_generation"]` listed only INPUT fields.** Seedream 5.0 Lite's *only* non-zero price is `output_cost_per_image` — free input, paid output — so it read as unpriced and would have been dropped even once whitelisted. **Third instance of this defect class**, after `tiered_pricing` (v1.16.19) and realtime `input_cost_per_second` (v1.16.26): a priced model vanishing because the vendor bills on an axis the tuple did not enumerate. Output fields are now listed.
- 🩹 **Fixed the Doubao friendly-name formatter, which assumed the family was always Seedance.** It hard-coded the literal `"Doubao-Seedance"` and used a regex that only stripped the `seedance` prefix — so the first non-Seedance volcengine SKU rendered as `Doubao-Seedance volcengine/doubao.seedream 5 0 Pro`: the prefix survived the failed substitution and was then split on `-`. The family is now **captured**, and the match doubles as a guard so an unrecognised key falls through to the generic formatter instead of producing that. All 32 existing Seedance / Dreamina names verified unchanged.
- ❌ **Excluded the Gemini Live pair** (`gemini-3.8-live`, `gemini-3.8-live-extended-thinking`, in both bare and `gemini/` forms). Both are `mode: realtime` with audio in and out — the modality the Google scope excludes — joining `gemini-3.1-flash-live-preview` and `gemini-3.5-live-translate-preview`. Like the transcribe pair in v1.16.22 they carry no `-preview` suffix, so nothing else kept them out; without these entries they would have entered alongside Seedream.

### v1.16.35 (2026-09-16)
- ➕ **Added `deepseek/deepseek-v4.1-flash`** as an alias of `deepseek-flash`, per request — **$0.30 / $1.20**, cache-hit **$0.006**, 1M context / 393,216 max output, vision. Exported total **157 → 158**.
- ⚠️ **It is a project alias, not a DeepSeek API name.** On [api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/pricing) `DeepSeek-V4.1-Flash` appears **only in the MODEL VERSION row**; the callable names are exactly `deepseek-flash`, `deepseek-v4-flash`, `deepseek-v4-flash-vision-exp` and `deepseek-v4-pro`. Upstream carries no `deepseek/deepseek-v4.1-flash` either — only third-party rehosts use the v4.1 spelling. **A request sent straight to api.deepseek.com under this name is expected to fail**; route it to `deepseek-flash`.
- ✅ **Mirrored, not hand-written.** New `DEEPSEEK_ALIAS_SOURCES` map + `apply_deepseek_alias` copy the canonical entry at build time, so the alias carries **no literal price** and cannot drift. Its `raw_data` is asserted equal to `deepseek-flash`'s; the two records differ only in `model_key` and `friendly_name`. Same mechanic as `NEWAPI_MIRROR_SOURCES`, minus the `litellm_provider` rewrite since the namespace is unchanged. An alias with a copied-out price is precisely the failure that rotted six overlays here (v1.16.18 / 20 / 23 / 24 / 29 / 30).
- 🔧 **Flattened the synth chain into `SYNTH_PIPELINE`.** It was a twelve-deep nested expression duplicated across `filter_all_models` and `get_filter_stats`, and its indentation had drifted out of step with its parentheses — inserting a step meant counting closing brackets in two places. Both call sites now iterate one shared ordered tuple, so they **cannot** diverge; the `stats.passed == len(filter_all_models)` invariant depends on exactly that.
  - **Proven behaviour-preserving**, not assumed: `filter_all_models` was run from the pre-refactor and post-refactor modules against the same upstream snapshot. Result — 0 removed, 0 changed, 1 added (the new alias).

### v1.16.34 (2026-09-16)
- ➕ **Restored `deepseek/deepseek-v4-flash` as a legacy alias** of `deepseek-flash`, per request. It was retired in v1.16.33; unlike the shut-down keys retired in v1.16.31–32 it still **resolves** — DeepSeek's footnote says the legacy name is *"still accepted… served by the DeepSeek-V4.1-Flash model and billed at the Flash price"* — so carrying it keeps existing callers working. Exported total **156 → 157**.
- ✅ **No price duplication risk.** Upstream holds `deepseek/deepseek-v4-flash` **byte-identical** to `deepseek/deepseek-flash` (verified field by field on 2026-09-16), so the alias tracks the V4.1 tariff automatically — **$0.30 / $1.20**, cache-hit **$0.006**, vision — and cannot drift from the canonical entry. In the export the two records differ only in `model_key` and `friendly_name`; their `raw_data` blocks are equal. No synth entry was added, which is the whole point: a hand-written copy is what would rot.
- ⚠️ **The alias's friendly name reads `DeepSeek-V4-Flash`, but the model behind it is V4.1-Flash.** The name derives from the key and the key is the legacy one. Prefer `deepseek-flash` for anything new.
- ❌ `deepseek/deepseek-v4-flash-vision-exp` stays **out**. It names an experimental vision variant that no longer exists as a distinct model, and V4.1-Flash has vision natively — so unlike `deepseek-v4-flash` that key is actively misleading, not merely redundant.

### v1.16.33 (2026-09-16)
- 🔴 **DeepSeek Flash was OVER-billing — the model was replaced and the price cut, and we had neither.** DeepSeek consolidated its Flash line into **DeepSeek-V4.1-Flash** and renamed the SKU to plain **`deepseek-flash`**, which the catalogue did not carry at all.

  | | Stored (V4-Flash) | Actual (`deepseek-flash`) | Delta |
  |---|---|---|---|
  | Input | $0.44 /M | **$0.30** /M | we charged **+47%** |
  | Output | $1.32 /M | **$1.20** /M | +10% |
  | Cache hit | $0.014 /M | **$0.006** /M | we charged **+133%** |

- ➕ Added **`deepseek/deepseek-flash`** — V4.1-Flash, **$0.30 / $1.20**, cache-hit **$0.006**, 1M context / 393,216 max output, **vision built in**, FIM in non-thinking mode. Upstream already carried it complete, so a whitelist entry was the only code needed.
- ❌ **Retired `deepseek/deepseek-v4-flash` and `deepseek/deepseek-v4-flash-vision-exp`.** ⚠️ Note the difference from v1.16.31–32: these are **not dead endpoints**. DeepSeek's footnote says the legacy names are *"still accepted, but the corresponding models have been retired, their requests are served by the DeepSeek-V4.1-Flash model and billed at the Flash price."* They are live aliases. They were dropped anyway because three keys pointing at one model is misleading, and `-vision-exp` in particular names an experimental vision variant that **no longer exists as a distinct model** — V4.1-Flash has vision natively.
- ✅ `deepseek/deepseek-v4-pro` verified **unchanged** ($1.32 / $3.96 / $0.044, no vision). DeepSeek also announced it is **continuing** V4-Pro service past 2026-09-14 with billing unchanged, so no action there.
- Exported total **157 → 156**.
- 🔎 **Third time an OpenAI key has entered the export with no decision made.** Regenerating surfaced `gpt-5.5-cyber` and `gpt-rosalind-research`, neither of which is on the official pricing page and neither of which has a model page on developers.openai.com. Both are now excluded — `gpt-5.5-cyber` is a superseded Daybreak model (the Cyber table lists only `gpt-5.6-sol` / `gpt-5.6-cyber`, and `gpt-5.4-cyber` is already scheduled for 2026-10-01 shutdown); `gpt-rosalind-research` belongs to the `*-deep-research` family already excluded. **OpenAI remains the only major provider with no reverse-whitelist** — its scope is enforced solely by exclusion patterns that a new key can simply fail to match. Flagged for the third time; fixing it properly means adding an `OPENAI_ALLOWED_KEYS` whitelist, which is a bigger change than any of these PRs.

### v1.16.32 (2026-09-14)
Same lifecycle sweep as v1.16.31, extended to every provider by scanning all 162 exported keys against upstream's `deprecation_date` and then verifying each hit on the vendor's own deprecations page. **34 of 162 carry a shutdown date; five had already passed — all OpenAI.**

- 🔴 **Retired five OpenAI models that OpenAI has already SHUT DOWN.** Calls to these fail; they are not merely superseded. Exported total **162 → 157**.

  | Key | Shutdown | Dead for | Replacement (already carried) |
  |---|---|---|---|
  | `gpt-4o-realtime-preview-2024-12-17` | **2026-05-07** | 4 months | `gpt-realtime-2.1` |
  | `gpt-5-chat-latest` | **2026-07-23** | 2 months | `gpt-5.6-sol` |
  | `gpt-5.1-chat-latest` | **2026-07-23** | 2 months | `gpt-5.6-sol` |
  | `gpt-5.2-chat-latest` | **2026-08-10** | 1 month | `gpt-5.6-sol` |
  | `gpt-5.3-chat-latest` | **2026-08-10** | 1 month | `gpt-5.6-sol` |

  That is **every `*-chat-latest` SKU the catalogue carried** — the whole family is dead. [developers.openai.com/api/docs/deprecations](https://developers.openai.com/api/docs/deprecations) labels its tables "Shutdown date" and defines the term explicitly: *"At the time of the shut down, the model or endpoint will no longer be accessible."*

- ⚠️ **Same structural gap as v1.16.31, different provider.** The four `*-chat-latest` keys entered via the `^gpt-.*-chat-latest$` `INCLUDE_PATTERN`, which admits the family wholesale and has no notion of lifecycle. The pattern is **kept** so a future chat-latest is still picked up — which also means it will be admitted with no decision made. `gpt-4o-realtime-preview-2024-12-17` had its own dedicated include line; that line is now **deleted**, so the generic `-preview-` and date-pattern rules exclude the model again without needing an `EXCLUDE_MODEL_KEYS` entry.
- 🔍 **`deprecation_date` is a usable signal, but only where upstream carries it.** 34 of 162 exported models have one. The field is never read by `should_exclude_with_reason`, so it is a manual check — but scanning it is far cheaper than reading five vendor deprecation pages, and it is what surfaced these five. Gemini's shutdowns (v1.16.31) were *not* all covered by it, so the vendor pages still matter.

- ⏳ **Shutdown calendar for models we still carry** (none actioned here):

  | Date | Models | Replacement |
  |---|---|---|
  | 2026-09-29 | `claude-sonnet-4-5` + dated snapshot | — |
  | **2026-10-02** | `gemini/gemini-2.5-flash-image` | `gemini-3.1-flash-image` ⚠️ *not* the one Google's table names |
  | 2026-10-15 | `claude-haiku-4-5` + dated snapshot | — |
  | 2026-10-23 | `gpt-4.1-nano`, `gpt-image-1`, `o3-mini`, `o4-mini` | `gpt-5.6-luna` / `gpt-image-2` / `gpt-5.6-sol` / `gpt-5.6-terra` |
  | 2026-11-24 | `claude-opus-4-5` + dated snapshot | — |
  | 2026-12-01 | `gpt-image-1.5`, `gpt-image-1-mini` | `gpt-image-2` |
  | 2027-01-20 | `gpt-realtime` | `gpt-realtime-2.1` |
  | 2027-02-26 | `whisper-1`, `gpt-4o-transcribe`, `gpt-4o-mini-transcribe` | `gpt-transcribe` / `gpt-live-transcribe` |
  | 2027-05-07 | `gemini/gemini-3.1-flash-lite` | `gemini-3.5-flash-lite` |

- ✅ **"Old but alive" is not the same as retired and was left alone**: `gemini-3.5-flash`, `gemini-3.6-flash`, `gemini-3-flash-preview`, `gpt-4o`, `gpt-4.1`, `o3` and the Gemini 2.5 family all carry **no** shutdown date. Whether to migrate off them is a cost decision, not a correctness one — though note `gemini-3.5-flash` ($1.50 / $9.00) is both older *and* double the price of `gemini-3.8-flash` ($0.75 / $3.75).
- ✅ Other providers are clean: Moonshot's `kimi-k2.5` / `moonshot-v1` family (retired 2026-08-31) and DeepSeek's `deepseek-chat` / `deepseek-reasoner` are all held out by their reverse-whitelists.

### v1.16.31 (2026-09-14)
- 🔴 **Retired four Gemini models that Google has already SHUT DOWN.** These were not merely old — calls to them fail. Exported total **166 → 162**.

  | Key | Shutdown | Evidence | Replacement (already in catalogue) |
  |---|---|---|---|
  | `gemini/gemini-3-pro-preview` | **2026-03-09** | models page labels it *"(Shut down)"* | `gemini-3.1-pro-preview` |
  | `gemini/gemini-3.1-flash-lite-preview` | **2026-05-25** | models page labels it *"(Shut down)"* | `gemini-3.1-flash-lite` |
  | `gemini/gemini-3-pro-image-preview` | **2026-06-25** | dropped from the models page entirely | `gemini-3-pro-image` |
  | `gemini/gemini-3.1-flash-image-preview` | **2026-06-25** | dropped from the models page entirely | `gemini-3.1-flash-image` |

  The oldest had been dead for **six months**. Every replacement was already carried, so nothing is left uncovered.

- ⚠️ **Root cause, and it is structural: nothing in the pipeline reads a lifecycle signal.** These entered via the `^gemini/gemini-[3-9].*-preview$` `INCLUDE_PATTERN`, which admits 3.x previews wholesale and has no notion of shutdown. Upstream carries a `deprecation_date` field on *some* entries, but `should_exclude_with_reason` never looks at it. **A retired model stays in the catalogue until someone reads the deprecations page by hand.** Reading [ai.google.dev/gemini-api/docs/deprecations](https://ai.google.dev/gemini-api/docs/deprecations) belongs in every Gemini sweep from now on.
- 🩹 **Corrected a wrong comment on `INCLUDE_PATTERNS`.** It claimed the include patterns shortcut `EXCLUDE_MODEL_KEYS`; they never have. `should_exclude_with_reason` checks provider rules, then `EXCLUDE_MODEL_KEYS`, *then* includes — so an exact-match exclusion always wins. The retirement above depends on that order being what the code actually does, not what the comment said.
- ✅ **`gemini/gemini-embedding-2` verified correct and left alone.** An earlier reading of the models page suggested the published ID was `gemini-embedding-2-preview`; the deprecations table settles it the other way — `gemini-embedding-2` (released 2026-04-22) has **no shutdown date**, while `embedding-2-preview` **shut down 2026-08-10** with `gemini-embedding-2` as its replacement. Upstream's `deprecation_date: 2026-08-10` on the `-preview` entry corroborates this.
- ⏳ **Calendar: `gemini/gemini-2.5-flash-image` shuts down 2026-10-02** — kept for now by decision. ⚠️ Google's own table names `gemini-3.1-flash-image-preview` as the replacement, but **that model shut down on 2026-06-25** (retired in this release). The real successor is **`gemini-3.1-flash-image`** (Nano Banana 2). Do not follow the published replacement column without checking whether the replacement is itself alive.
- 📅 Also announced: `gemini/gemini-3.1-flash-lite` shuts down **2027-05-07**, replacement `gemini-3.5-flash-lite`. No action needed yet.

### v1.16.30 (2026-09-14)
Full audit of all **20 `gemini/*` entries** against [ai.google.dev/gemini-api/docs/pricing](https://ai.google.dev/gemini-api/docs/pricing). 19 were correct; one was wrong by 2×.

- 🔴 **`gemini/gemini-3.6-flash` was OVER-billing by 100%.** `GOOGLE_SYNTH_DATA` pinned **$1.50 in / $7.50 out / $0.15 cache**; the real current rate is **$0.75 / $3.75 / $0.075**. The pricing page reads *"$0.75 through December 31, 2026. **$1.50 starting January 1, 2027**"* — the overlay had captured the **second sentence**. Upstream carries the correct effective rate (identical to 3.7-flash and 3.8-flash, which share the same time-boxed tariff), so the entry was **deleted** rather than corrected. It also pinned `max_output_tokens` `65535` against upstream's `65536`.
- ⚠️ **New rule: when a vendor publishes a dated price change, store the rate in effect *today* and schedule a re-check — never pre-load the future one.** An overlay cannot know what day it is, so a future price written today is simply a wrong price until the switchover. `gemini-3.7-flash` and `gemini-3.8-flash` carry the same 2027-01-01 increase and deliberately have **no overlay at all**; upstream already tracks the effective rate. This is the same failure shape as the DeepSeek "384K" misread (v1.16.23) — acting on one half of a two-part statement.
- ♻️ **`gemini/gemini-3.5-flash-lite` overlay deleted** — byte-identical to upstream on every field, pure redundancy. Fifth and sixth overlays retired on the standing rule (after v1.16.18 / 20 / 23 / 24 / 29): **delete an overlay once upstream catches up.**
- 🔻 **`gemini/gemini-3.1-flash-lite-image` shrunk from 21 fields to 1.** Prices matched upstream, but on capabilities the old overlay was *mostly wrong* — verified against the official model page:

  | Field | Overlay | Upstream | Official page | Winner |
  |---|---|---|---|---|
  | `max_output_tokens` | 32768 | 4096 | **4,096** | upstream (overlay was 8× high) |
  | `supports_prompt_caching` | True | False | **Not supported** | upstream |
  | `supports_response_schema` | True | False | **Not supported** | upstream |
  | `supports_web_search` | True | *(unset)* | **Not supported** | upstream |
  | `supports_function_calling` | False | True | **Not supported** | **overlay** |

  Only the last row survives, as a one-field partial overlay.
- ➕ **Added `gpt-live-1`** — OpenAI's full-duplex voice model, **$0.05 per minute** billed per second (upstream `input_cost_per_second` 8.333e-04 × 60). Exported total **165 → 166**.
- 🔎 **Structural note surfaced by `gpt-live-1`: the OpenAI audio "allow-list" is not a whitelist.** It is a set of exceptions to `EXCLUDE_PATTERNS`, so `gpt-live-1` — which matches neither `^gpt-realtime` nor `^gpt-audio` — entered the export **on its own** the first time upstream published it, without any decision being made. It is now listed explicitly for the record. Any future OpenAI key that dodges those patterns will likewise be admitted automatically. Unlike DeepSeek / Moonshot / DashScope / Z.AI, OpenAI has no reverse-whitelist.
- ⚠️ `gpt-live-1` has **no token pricing at all**, so its top-level `input_cost_per_token` / `output_cost_per_token` export as `0`. The real rate is `input_cost_per_second` in `raw_data` — the same top-level-schema blind spot flagged for the image family in v1.16.28.
- ✅ Verified unchanged: the other 19 Gemini entries, including `gemini-3.8-flash` ($0.75 / $3.75 / $0.075), `gemini-3.5-flash` ($1.50 / $9.00 / $0.15), `gemini-3.1-pro-preview` ($2 / $12 / $0.20), `gemini-2.5-pro` ($1.25 / $10 / $0.125) and the three Nano Banana image SKUs.

### v1.16.29 (2026-09-10)
- 🔴 **`zai/glm-5.3-flash` (and its `bigmodel/` mirror) was under-billing by 50%.** z.ai's flat 50% promotion ended at **24:00 on 2026-09-09 (UTC+8)** exactly as announced. Reverted to list on schedule:

  | | Promo (before) | List (after) |
  |---|---|---|
  | Input | $0.075 /M | **$0.15** /M |
  | Output | $0.25 /M | **$0.50** /M |
  | Cached input | $0.015 /M | **$0.03** /M |

- ✅ **Verified before acting, not trusted from the calendar note** — the v1.16.20 lesson, where a scheduled `claude-sonnet-5` revert turned out to be wrong because Anthropic cancelled the increase. Here the revert was genuinely due.
- 🔍 **Confirmed by the markup, not the number** (the v1.16.24 `qwen3.7-max` method). docs.z.ai renders a discounted cell as a price **pair**; on 2026-09-04 the GLM-5.3-Flash row read `$0.15 $0.075 | $0.03 $0.015 | … | $0.50 $0.25`. Today the same row is five bare `<td>` cells with single values — the *pair* is gone, not merely the smaller number.
- ♻️ **The price fields were deleted, not edited.** Upstream now carries the list price verbatim, so keeping our own copy would duplicate it and rot the moment z.ai moves again (v1.16.18 / 20 / 23 / 24). `supports_vision`, `mode`, `max_output_tokens` and the rest also now come from upstream; the entry shrank from a 10-field wholesale record to a **one-field partial overlay**, which `ZAI_SYNTH_DATA` already does for `zai/glm-4.5v` and the GLM-4.5 family.
- ⚠️ **That surviving field is `max_input_tokens: 1000000`, because upstream has it wrong.** Upstream says `1048576` — "1M" read as 1024². It is one million: [docs.z.ai](https://docs.z.ai/guides/vlm/glm-5.3-flash) says *"context lengths of up to one million tokens"* in prose, and upstream's own `zai/glm-5.2` / `zai/glm-5.3`, same 1M context, both say `1000000`. **This is the mirror image of DeepSeek V4 (v1.16.23)**, where the page said "384K" and the API really did take 384×1024 = 393,216. Neither the round number nor the binary one is safe by default — check which unit the vendor spells out.
- `bigmodel/glm-5.3-flash` picked the change up automatically: per the mirror mechanic `apply_bigmodel_synth` copies prices from the `zai/` sibling, so the revert lives in exactly one place. `zai/glm-5.3` is unaffected ($1.4 / $4.4 / $0.26, verified unchanged today). Exported total stays **165**.

### v1.16.28 (2026-09-09)
- 🔴 **Every OpenAI `gpt-image-*` SKU was under-billing cached image tokens by 20–50%.** Each publishes *two* cache rates — one for text input, a higher one for image input — and LiteLLM's single `cache_read_input_token_cost` can only hold one. We hold the text rate (matching upstream), so cached image tokens were being billed at the text rate. This affects the whole family, not just the 2.5 pair flagged in v1.16.27:

  | Model | Text cache | Image cache | Shortfall |
  |---|---|---|---|
  | `gpt-image-1` | $1.25 /M | **$2.50** /M | **−50%** |
  | `gpt-image-1-mini` | $0.20 /M | **$0.25** /M | **−20%** |
  | `gpt-image-1.5` | $1.25 /M | **$2.00** /M | **−37.5%** |
  | `gpt-image-2` | $1.25 /M | **$2.00** /M ⚠️ | −37.5% |
  | `gpt-image-2.5-sunburst` | $1.25 /M | **$2.00** /M | −37.5% |
  | `gpt-image-2.5-flare` | $1.25 /M | **$2.00** /M | −37.5% |

- Adds **`cache_read_input_image_token_cost`** to all six. This is a **project-invented field** — LiteLLM's only image cost keys are `input_cost_per_image[_token]`, `output_cost_per_image[_token]` and `input_cost_per_image_above_128k_tokens`, none of them cached.
- **Why a new key rather than putting $2 into the existing one** (the call deferred in v1.16.27): reusing `cache_read_input_token_cost` would corrupt its meaning and over-bill cached *text* by 60%. A correctly-named new key has neither problem — existing consumers ignore it, so the change is non-breaking, and upstream can never overwrite it because upstream has no such key. The v1.16.27 reasoning ("don't invent a value locally") applies to *reusing an existing field*; it was never an argument against *adding* one.
- ⚠️ **Recording the rate is not yet billing it.** Downstream billing must learn to read this field before the shortfall closes. Until then this is documentation in a machine-readable shape.
- ⚠️ **`gpt-image-2`'s $2 is inferred, not quoted.** Its model page carries no pricing tables at all (checked twice on 2026-09-09). Basis: the `gpt-image-2.5-sunburst` and `-flare` pages both state *"Token rates match GPT Image 2"* and both publish $2 image cached input. Marked as inferred in the code; replace with a quote if OpenAI publishes one.
- ✅ **Gemini image models correctly have no such field.** [ai.google.dev](https://ai.google.dev/gemini-api/docs/pricing) prices Gemini image input as a single `$2.00 (text/image)` rate — one input tariff covering both modalities, so there is no second rate to store. OpenAI is dual-track, Google is single-track; the `None` on all six `gemini/*-image*` entries is the data source's shape, not a gap.

### v1.16.27 (2026-09-09)
- Add the **GPT Image 2.5** pair: **`gpt-image-2.5-sunburst`** (most capable, for workflows where editing precision matters) and **`gpt-image-2.5-flare`** (fastest, high-quality everyday generation). Exported total **163 → 165**; pure addition, no existing entry changes.
- ⚠️ **There is no bare `gpt-image-2.5`.** OpenAI ships this generation as two named variants and the official model index lists only those — a request for "gpt-image-2.5" resolves to the pair, not a single SKU. Their dated default snapshots (`-2026-09-08`) are excluded by the usual `date_pattern` rule.
- **Pre-staged via `OPENAI_SYNTH_DATA`** — BerriAI upstream carries no `gpt-image-2.5*` key at all (verified 2026-09-09), so both are injected wholesale. Identical tariff, which [developers.openai.com](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst) states outright (*"Token rates match GPT Image 2"*):

  | | Input | Cached input | Output |
  |---|---|---|---|
  | Text tokens | $5.00 /M | $1.25 /M | not billed — these models emit images |
  | Image tokens | $8.00 /M | $2.00 /M | **$30.00 /M** |

- ⚠️ **The $2/M cached-image rate is not representable, and is deliberately not stored.** LiteLLM has exactly one cache field (`cache_read_input_token_cost`) and no `cache_read_input_image_token_cost` counterpart. These entries carry the **$1.25 text** rate — which is precisely what upstream stores for `gpt-image-2`, whose tariff is identical. Storing `$2` instead would over-bill cached text by 60% *and* leave two SKUs with the same published tariff carrying different numbers, which is how overlays start rotting (v1.16.18 / 20 / 23 / 24). The gap spans the whole `gpt-image` family and predates 2.5; closing it means adding a field upstream, not inventing a value here.
- 🩹 Fixed a stale docstring on `apply_openai_synth`: it claimed the synth "only patches keys already present, never injects wholesale models", contradicting both the inline comment directly beneath it and the code, which has injected `tts-1` / `tts-1-hd` since v1.15.x. Now states the same two-behaviour contract as `apply_anthropic_synth`.
- No formatter changes needed — the existing rules already render `GPT Image 2.5 Sunburst` and `GPT Image 2.5 Flare`.

### v1.16.26 (2026-09-04)
- Bring the **OpenAI audio / realtime allow-list up to the current generation** — it had been frozen on `gpt-realtime` + `gpt-4o-realtime-preview-2024-12-17` while OpenAI shipped two whole generations past it. Adds seven SKUs, all verified against the *"Realtime and audio generation models"* and *"Transcription models"* tables of [developers.openai.com/api/docs/pricing](https://developers.openai.com/api/docs/pricing). Exported total **156 → 163**; pure addition, no existing entry changes.

  | Key | Kind | Official rate |
  |---|---|---|
  | `gpt-realtime-2.1` | realtime | audio **$32 / $0.40 / $64** · text $4 / $0.40 / $24 · image $5 / $0.50 |
  | `gpt-realtime-2.1-mini` | realtime | audio **$10 / $0.30 / $20** · text $0.60 / $0.06 / $2.40 · image $0.80 / $0.08 |
  | `gpt-realtime-translate` | realtime | **$0.034 / minute** |
  | `gpt-realtime-whisper` | ASR | **$0.017 / minute** |
  | `gpt-live-transcribe` | ASR | **$0.017 / minute** |
  | `gpt-transcribe` | ASR | **$0.0045 / minute** |
  | `gpt-4o-transcribe` | ASR | **$2.50 / $10.00** · $0.006 / minute |

- 🔴 **Latent bug fixed: `PRICE_FIELDS_BY_MODE["realtime"]` did not list `input_cost_per_second`.** `gpt-realtime-translate` is quoted purely per minute and carries **no token price at all**, so it read as unpriced and would have been dropped by `should_exclude_due_to_price` even once allow-listed. Same class of defect as the `tiered_pricing` blind spot fixed in v1.16.19 — a priced model silently vanishing because the vendor bills on an axis this table did not enumerate. Anything mode-gated on a price-field list needs the vendor's *whole* billing surface, not the common case.
- 🔓 **ASR scope widened to full-fat transcription.** `gpt-4o-transcribe`, `gpt-transcribe` and `gpt-live-transcribe` sat in `EXCLUDE_MODEL_KEYS` under a deliberate "mini SKU only" policy whose own comment said to promote them if the scope ever widened. It has. `gpt-4o-transcribe-diarize` stays excluded — unlike the other three it is **absent from the pricing page's Transcription table**, so there is no authoritative rate to carry.
- ❌ **Not added: `gpt-realtime-2`, `gpt-realtime-1.5`, `gpt-realtime-mini`.** Superseded snapshots that the pricing page no longer lists. Upstream prices `gpt-realtime-2` *identically* to `2.1` — which is the tell that it is the same model under an older label rather than a distinct SKU.
- ✅ Kept (not retired): `gpt-realtime`, `gpt-4o-realtime-preview-2024-12-17`, `gpt-4o-mini-tts`, `tts-1`, `tts-1-hd`, `whisper-1`. None appear on the current pricing page, but all still have live model pages on developers.openai.com, so this release is purely additive. Revisit when OpenAI publishes retirement dates.
- No formatter changes were needed — the existing rules already render `GPT Realtime 2.1`, `GPT Realtime 2.1 mini` (lowercase `mini`, matching `GPT-4o mini`), `GPT Realtime Translate`, `GPT Live Transcribe` and `GPT Transcribe` correctly.

### v1.16.25 (2026-09-04)
- Add **`moonshot/kimi-k2.6`** — **$0.95 / $4.00** per M, cache-hit **$0.16**, 262,144 context, text + image + video input, thinking and non-thinking modes. It has been on the official [Model List](https://platform.kimi.ai/docs/models)'s "Multi-modal Model" table all along; we had simply never whitelisted it. Exported total **155 → 156**.
- ✅ **Whitelisted only, no synth entry.** Upstream carries K2.6 complete and matching the official [pricing page](https://platform.kimi.ai/docs/pricing/chat-k26) field for field, including `supports_vision` and `supports_video_input`. Adding a `MOONSHOT_SYNTH_DATA` entry would only create a second place to keep in sync — the same reasoning that retired four overlays in v1.16.18/20/23/24. K3 and the two K2.7 Code SKUs stay pre-staged because upstream still does not carry them.
- 📄 **New `#### Moonshot (Kimi)` section in Provider-Specific Rules.** The provider had no rules block, which is part of why the K2.6 gap went unnoticed. It now states the scope rule explicitly — *exactly the "Multi-modal Model" table, nothing else* — and names what the whitelist is holding back: `kimi-k2.5` and the `moonshot-v1-*` family (retired **2026-08-31**), the `kimi-k2-*` previews (retired **2026-05-25**), `kimi-latest*` and `kimi-thinking-preview`, all of which upstream still carries and all of which now return 404.
- Re-verified the three existing SKUs against platform.kimi.ai on 2026-09-04: prices, cache-hit rates and context windows unchanged.

### v1.16.24 (2026-09-04)
- 🔴 **`dashscope/qwen3.7-max` was under-billing by 50%.** Its 50%-off promotion has ended; we were still storing the discounted price. Corrected **$1.25 / $3.75 / $0.25** → **$2.5 / $7.5 / $0.5** per M. No other SKU is affected — `qwen3.7-plus` is still 20% off in both tiers, and `qwen3.7-flash` was never discounted. Exported total stays **155**.
- ♻️ **Fixed by deleting the `DASHSCOPE_SYNTH_DATA` entry, not by editing its numbers.** The entry existed *solely* to overlay the effective price onto upstream's list price; with the promotion gone, effective **is** list, which is exactly what upstream carries. Everything else in the entry was already identical upstream (`max_input_tokens` 991,808, `max_output_tokens` 65,536, function calling, tool choice, reasoning, prompt caching), and the two negative flags were no-ops — upstream leaves `supports_vision` unset, and `supports_json_output` reads `supports_json_mode` with a `False` default. Fourth overlay retired on the same rule: **delete an overlay once upstream catches up.**
- 🔍 **New detection rule: read the markup, not the number.** A lapsed promotion and a genuine price rise are indistinguishable in rendered text. qwencloud's price cells are machine-readable — a discounted cell renders `originalPrice` + `discountedPrice` + `discountTag` spans, an undiscounted one is a bare string. The `qwen3.7-max` row now has three bare cells while `qwen3.7-plus` in the same table still carries the full triple, which is what confirmed the lapse rather than the price alone. Documented in both the DashScope rules section and `DASHSCOPE_SYNTH_DATA`.
- `qwen3.7-max` remains **text-only** (absent from both image-count tiers of the official vision docs); that rationale moved into the retirement note so it is not lost with the entry.

### v1.16.23 (2026-09-04)
- Add **`deepseek/deepseek-v4-flash-vision-exp`** — the vision-capable sibling of V4-Flash, listed on the official [Model Details](https://api-docs.deepseek.com/quick_start/pricing/) table alongside V4-Flash and V4-Pro. Identical tariff and limits to V4-Flash (**$0.44 / $1.32** per M, cache-hit **$0.014**, 1M context / 393,216 max output); adds image input (converted to input tokens by image dimension) and drops FIM Completion. Upstream carries it complete, including `supports_vision: true`, so the whitelist entry was the only code needed. Exported total **154 → 155**.
- 🔴 **Retire `DEEPSEEK_SYNTH_DATA` / `apply_deepseek_synth` — the overlay had gone from redundant to wrong in two directions.** It was written when upstream trailed the 2026-08 tariff and pinned `max_output_tokens` at `8192`. Upstream has since caught up on both, and re-reading the official page live today showed the overlay was mis-stating every V4 SKU:

  | | Overlay (before) | Official / upstream (after) | Effect |
  |---|---|---|---|
  | V4-Flash input | $0.4286 /M | **$0.44** /M | under-billed 2.7% |
  | V4-Flash output | $1.286 /M | **$1.32** /M | under-billed 2.7% |
  | V4-Pro input / output | $1.286 / $3.857 | **$1.32 / $3.96** | under-billed 2.7% |
  | `max_output_tokens` | `384000` | **`393216`** | wrong by 9,216 tokens |

- 💱 **Root cause of the price gap: the official page is denominated in USD, and we were deriving USD from the CNY book at our own policy rate.** DeepSeek's implied FX is **6.818**, not our `7.0`. This is the same failure as the Qwen cache-price episode — *read the vendor's published value; do not derive it from a ratio or a rate we chose.* `_cny_per_m_to_usd_per_token` is now documented as applying only to vendors that publish CNY **and no USD book** (Volcengine Seedance is the last one).
- 📏 Root cause of the context gap: `384000` was a decimal reading of the page's "MAXIMUM: 384K". The API takes **384 × 1024 = 393,216**, which upstream had right all along.
- ♻️ Third overlay to rot this way, after the `gpt-5.6` flex entries (v1.16.18) and the `claude-sonnet-5` introductory entry (v1.16.20). The rule stands: **delete an overlay once upstream catches up.** DeepSeek now flows through untouched.
- ✅ Peak-vs-off-peak policy is unchanged and still needs no overlay: upstream carries the **peak** rate (the ceiling, so we never under-bill), and off-peak is exactly `0.5x`. Corrected the documented window to the official `01:00–04:00` / `06:00–10:00` **UTC**, Mon–Fri.

### v1.16.22 (2026-09-04)
- Add **`gemini/gemini-3.8-flash`** — Gemini 3.8 Flash, Google's most capable Flash model: **$0.75 / $3.75** per M, cache **$0.075**, 1,048,576 context / 65,536 output, vision. Upstream data matches [ai.google.dev pricing](https://ai.google.dev/gemini-api/docs/pricing) exactly, so **no synth entry was needed** — only a regeneration. Exported total **153 → 154**.
- ⏳ **Scheduled increase on 2027-01-01.** Google publishes the current rate as time-boxed: *"$0.75 through December 31, 2026. $1.50 starting January 1, 2027"*, with output $3.75 → $7.50 and cache $0.075 → $0.15. Upstream already carries the effective rate, so **no overlay was added** — per v1.16.20, an overlay that merely duplicates upstream becomes a liability the moment the vendor moves. Re-check upstream after the switchover instead.
- ❌ Exclude the two new Gemini speech SKUs, `gemini/gemini-3.5-transcribe` and `gemini/gemini-3.5-transcribe-live` — same Google scope rule that already excludes the TTS and live-translate previews (chat + Embedding + `gemini-*-image*`; audio is not in it). Unlike those, these carry **no** `-preview` suffix, so nothing else was keeping them out: without explicit `EXCLUDE_MODEL_KEYS` entries they would have entered the export alongside 3.8 Flash.
- ⏸️ **Defer `gemini/gemini-omni-1.1-flash`.** ai.google.dev calls it *"our next-generation video generation and editing model"*, yet upstream classifies it as `mode: chat` with only the $1.50 in / $9.00 out text rates. The published tariff has a second output tier — **$17.50 per M for video output** — that the chat shape cannot express, so importing it as-is would under-bill video output by roughly half. Excluded for now with a code comment saying what has to change to admit it.

### v1.16.21 (2026-09-04)
- Add three new flagship SKUs. Exported total **150 → 153**; no existing entries changed.

  | Key | Friendly name | Input / Output | Cache read | Ctx / max out | How |
  |---|---|---|---|---|---|
  | `claude-fable-5-1` | Claude Fable 5.1 | $10 / $50 | **$0.25** | 1M / 128K | upstream, no code change |
  | `claude-mythos-5-1` | Claude Mythos 5.1 | $10 / $50 | **$0.25** | 1M / 128K | pre-staged (not upstream) |
  | `gpt-6-astra` | GPT-6 Astra | $10 / $50 | $1 | **1.05M** / 128K | upstream + context overlay |

- ⚠️ **The Claude 5.1 pair uses a 0.025x cache ratio**, not the 0.1x the rest of the family pays — $0.25 against $10 input, where `claude-fable-5` / `claude-mythos-5` pay $1. Stated in the pricing-page footnote: *"0.1x base input price (0.025x on Claude Fable 5.1 and Claude Mythos 5.1)"*. Upstream independently carries the $0.25 for `claude-fable-5-1`, corroborating it.
- `claude-mythos-5-1` is injected via `ANTHROPIC_SYNTH_DATA`, same as `claude-mythos-5`: Project Glasswing is limited-availability and BerriAI upstream carries neither Mythos SKU.
- 🔴 **`gpt-6-astra` hit the same upstream context defect as the gpt-5.6 family** — `max_input_tokens` reported as `922000` (GPT-5.5's figure) against the official **1,050,000** on [developers.openai.com](https://developers.openai.com/api/docs/models/gpt-6-astra) (verified on both the model page and the models index). `OPENAI_SYNTH_DATA` overlays **only** that field: all 27 of upstream's price fields were checked against the official pricing table and match exactly — short context $10 / $1 cached / $12.50 write / $50 out, long context (>272K) $20 / $2 / $25 / $75, plus the flex / priority / batch variants — so none of them are overlaid, per the v1.16.18 lesson about stale price overlays.
- No new naming rules were needed: the existing formatters already render `Claude Fable 5.1`, `Claude Mythos 5.1` and `GPT-6 Astra` correctly.

### v1.16.20 (2026-09-01)
- **Retire the `claude-sonnet-5` introductory-price overlay** — and *not* because the window expired. The v1.15.x note said to restore $3 / $15 today; that would have been wrong. [platform.claude.com pricing](https://platform.claude.com/docs/en/about-claude/pricing) now states: *"The $2/$10 per million input/output token pricing for Claude Sonnet 5, announced at launch as introductory pricing through August 31, 2026, **is now the standard price**. The previously scheduled increase to $3/$15 per million input/output tokens on September 1, 2026 **will not occur**."*
  - The $2 / $10 / $0.20 / $2.50 rate is permanent, and LiteLLM upstream carries it verbatim — verified field by field on 2026-09-01, all four identical to the overlay
  - So the overlay was deleted as a **no-op**, not swapped for different numbers. Proven by running the filter over one upstream snapshot with and without the overlay: **zero entries differ**, and `filtered_models.json` is unchanged (exported total stays **150**)
  - ⚠️ Lesson recorded in code and in the Anthropic rules section: **delete an overlay once upstream catches up.** A redundant overlay silently pins values the moment the vendor moves next — exactly how the `gpt-5.6` `*_above_272k_flex` overlays came to bill flex long-context output at $22.50/M against a real $15/M (v1.16.18)

### v1.16.19 (2026-08-29)
- Add **DashScope (阿里云百炼 / Alibaba Cloud Model Studio)** as a provider with the **Qwen 3.8 generation** (3 SKUs). Source: [qwencloud.com/pricing/api](https://www.qwencloud.com/pricing/api), snapshot 2026-08-29.

  | Key | Friendly name | Input | Output | Implicit cache | Context / out |
  |---|---|---|---|---|---|
  | `dashscope/qwen3.8-flash` | Qwen3.8-Flash | $0.15 | $0.47 | $0.016 | 991,808 / 131,072 |
  | `dashscope/qwen3.8-max` | Qwen3.8-Max | $2 | $6 | $0.25 | 991,808 / 131,072 |
  | `dashscope/qwen3.8-2.4t-a95b` | Qwen3.8-2.4T-A95B | $2 | $6 | $0.25 | 991,808 / 131,072 |

  All three are single-tier on the official tariff, multimodal, and carry `supports_reasoning` / `supports_tool_choice` / `supports_prompt_caching` to match the upstream `dashscope/*` entry shape.
  - `PROVIDERS` + `PROVIDER_MAPPING` gain `dashscope`; `DASHSCOPE_ALLOWED_KEYS` + `DASHSCOPE_SYNTH_DATA` + `apply_dashscope_synth` follow the established injector shape; `format_model_name` emits `Qwen3.8-Flash`
  - **Namespace:** *DashScope* is the API/SDK identifier (`dashscope.aliyuncs.com`, `DASHSCOPE_API_KEY`) for the service branded 百炼 / Model Studio. Verified all 45 upstream keys use `litellm_provider: "dashscope"` and the `dashscope/` prefix, with no competing `bailian` / `alibaba` / `aliyun` label — so matching it lets a future upstream key merge instead of collide. **Unrelated to ModelScope (魔搭)**, Alibaba's open-weights hub, which has no upstream provider label
  - **Currency:** International **USD**, native. Alibaba keeps two books — domestic 百炼 in CNY (`qwen3.8-flash` at 0.8 / 2.7 CNY) and International in USD — and upstream's `dashscope/*` prices are the USD ones (`dashscope/qwen3.8-max` is `$2 / $6` upstream vs `12 / 36` CNY on 百炼, which is *not* 12÷7). Injected wholesale: upstream has no `qwen3.8-flash` key, and its flash-tier siblings carry no price at all
  - **Cache prices are read from the published table, never derived.** The implicit-cache ratio varies per model *and* per currency — `qwen3.8-flash` is $0.016 against $0.15 (10.7%) while `qwen3.8-max` is $0.25 against $2 (12.5%), and the CNY book differs again (`qwen3.8-flash` ¥0.1 against ¥0.8 = 12.5%). The Context Cache doc's *"typically 10% explicit / 20% implicit"* is a rule of thumb, not a tariff
  - `dashscope/qwen3.8-max` is **whitelisted with no synth entry** — upstream already carries it and its prices match qwencloud field for field ($2 / $6 / $0.25), so a synth entry would only add a second place to keep in sync
  - **Context and max output come from the published spec chips**, not inference: every [qwencloud.com/models](https://www.qwencloud.com/models) card in the 3.8 family shows *"1 M Context"* and *"131.1 K Max Out"*, so all three carry 991,808 / 131,072 (`max_input_tokens` uses the concrete 991,808 that upstream already carries for `qwen3.8-max` — Alibaba publishes 最大输入 as the 1,000,000 window minus an 8,192 reserve)
  - **`supports_vision: true` on all three.** `qwen3.8-flash` and `qwen3.8-max` are tagged *"Text & Code | Image | Video"* on their model cards, and the official vision docs put flash in the top image-input tier (*"up to 2,048 images"*). `qwen3.8-2.4t-a95b` has no explicit modality tag row — it is the open-source build of the same 2.4T flagship as `qwen3.8-max`, and its own card lists multimodal benchmarks (BabyVision 82.0, OSWorld 86.1); this is weaker evidence than the other two and is flagged as such in code
  - **3.7 and older are deliberately out of scope for now.** `qwen3.7-plus`, `qwen3.7-flash` and `qwen3.6-max-preview` are tiered by request input size (阶梯计价), which the flat `input_cost_per_token` schema cannot express — LiteLLM models this with a `tiered_pricing` array that `should_exclude_due_to_price` does not read, which is also why upstream's own `dashscope/qwen-flash` never reaches the export despite being priced. `qwen3.7-max` is single-tier but runs a 50%-off promotion with no published end date, so it needs the list-vs-effective call made first
  - `supports_vision: true`, per the official vision docs' top image-input tier: *"Qwen3.8-Max, Qwen3.8-Flash, Qwen3.7-Plus series: Up to 2,048 images"*. An earlier read of the "选择模型 / Recommended models" page suggested text-only; that page is a curated shortlist ending in 查看更多, so absence from it proves nothing — the rules section now warns against that inference
  - `qwen3.8-flash-next` was **not** added: it is an open-weights release (Qwen4-architecture preview) hosted on ModelScope / HuggingFace, absent from both the CN and International Model Studio pricing tables, and therefore not a billable SKU
- Also adds the Qwen **3.7** generation (`qwen3.7-max`, `qwen3.7-plus`, `qwen3.7-flash`) and, with it, **tiered-pricing support**:
  - `should_exclude_due_to_price` gains `_has_tiered_price()`, so a SKU priced only via `tiered_pricing` is no longer dropped as "zero price". That bug is why upstream's own `dashscope/qwen-flash` never reached the export despite being priced — its prices live in a `tiered_pricing` array the validator did not read
  - `qwen3.7-plus` (2 tiers) and `qwen3.7-flash` (3 tiers) carry the full ladder in `tiered_pricing`, plus flat fields set to the **highest tier** so a tier-unaware consumer over-bills rather than under-bills
  - **Effective (post-discount) prices**, per request: `qwen3.7-max` $1.25 / $3.75 / $0.25 (50% off $2.5 / $7.5 / $0.5); `qwen3.7-plus` 20% off in both tiers. ⚠️ No published end date, so unlike the GLM-5.3-Flash overlay there is no revert to schedule — list prices are recorded inline in the code for an easy restore
  - `qwen3.7-max` is **text-only**: it appears in neither image-count tier of the official vision docs, and upstream leaves `supports_vision` unset. `qwen3.7-plus` (2,048 images) and `qwen3.7-flash` (256 images) are multimodal
- Exported total **144 → 150** (+6); no existing entries changed.

### v1.16.18 (2026-08-26)
- **LiteLLM upstream sync.** No models added or removed (total stays **144**); the substance is a GPT-5.6 price cut and the removal of an overlay that would have blocked it.
- **`gpt-5.6` / `gpt-5.6-sol` price cut, verified at source.** developers.openai.com now lists **GPT-5.6 Sol at `$4 • $20`** (input • output), down from the `$5 • $30` read off the same page on 2026-08-21; `gpt-5.6` is the alias that routes to Sol, so it moves with it. Every derived tier moved proportionally: cached read `$0.50 → $0.40`, cache write `$6.25 → $5`, and all batch / flex / priority / above-272K variants. `gpt-5.6-terra` (`$2 • $12`) and `gpt-5.6-luna` (`$0.20 • $1.20`) are **unchanged** — re-checked terra's model page directly.
- 🔴 **Removed the four `*_above_272k_tokens_flex` overlays from all four `gpt-5.6` entries in `OPENAI_SYNTH_DATA`.** These were added in v1.16.1 because upstream lacked the fields. Upstream now supplies them — and for `terra` / `luna` its values match ours **exactly**, which is what makes trusting it for `sol` justified. Had the overlay stayed, it would have pinned the **pre-cut** numbers on top of the corrected upstream data and billed flex long-context output at **$22.50/M against a real $15/M**. The `max_input_tokens: 1050000` overlay stays (upstream still reports GPT-5.5's `922000`), and its comment now records why the flex fields left, so nobody re-adds them blindly.
- Minor upstream metadata, accepted as-is: `supports_legacy_thinking: true` on `claude-sonnet-4-6` / `claude-opus-4-6` / `claude-opus-4-6-20260205`; `thinking_always_on: true` on `claude-fable-5` / `claude-mythos-5`; `gemini/gemini-3.1-flash-lite-image` `supports_reasoning` **true → false** (upstream churn — it was set true in the 2026-08-21 sync; not a billing field).
- `stats.passed == len(filter_all_models) == 144` holds; GLM-5.3-Flash, BytePlus, DeepSeek and the realtime allow-list are unaffected.

### v1.16.17 (2026-08-26)
- Add **GLM-5.3-Flash** (`zai/glm-5.3-flash`) — the first **natively multimodal** model in the GLM-5 series (320B total / 18B activated). Sources: [docs.z.ai/guides/vlm/glm-5.3-flash](https://docs.z.ai/guides/vlm/glm-5.3-flash) + [pricing](https://docs.z.ai/guides/overview/pricing), snapshot 2026-08-26.
  - **1M context / 128K max output** — z.ai states its text parameters are "consistent with GLM-5.3, with support for a 1M-token context window"
  - **`supports_vision: True`, set explicitly.** The key has no `v` infix, so the `_GLM_VISION_KEY` auto-inference used for `glm-*v` / `glm-ocr` does not match it. Being a VLM whose id doesn't look like one, this is the first SKU that needs the flag hard-set in `ZAI_SYNTH_DATA`
  - **Promotional price stored, not list.** z.ai: *"GLM-5.3-Flash is available at a 50% discount (strikethrough prices are list prices). The promotion ends at 24:00 on September 9, 2026 (UTC+8, Singapore time)."* List $0.15 / $0.03 / $0.50 per M (input / cached / output) → effective **$0.075 / $0.015 / $0.25**. The discount is **unconditional**, so the effective rate is what callers are actually billed — same treatment as `ANTHROPIC_SYNTH_DATA`'s introductory overlays, and deliberately unlike `BYTEPLUS_SYNTH_DATA`, which stores list because those campaigns are gated on account balance / savings-plan tier. **Revert to list on 2026-09-10**; the exact values to restore are in the code comment
  - `bigmodel/glm-5.3-flash` added as the domestic mirror (confirmed available on the bigmodel gateway at the same price). Per the usual mirror mechanic its prices are **not** written into `BIGMODEL_SYNTH_DATA` — `apply_bigmodel_synth` copies them from the `zai/` sibling, so the promo rate and its 2026-09-10 revert are maintained in exactly one place. `supports_vision` *is* stated there, since that is metadata rather than a mirrored price field
- Also promotes `zai/glm-5.3` from *pre-staged guess* to *verified*: v1.16.10 staged it by mirroring GLM-5.2 before z.ai published rates; the published rates ($1.4 / $0.26 / $4.4) turn out identical, so the numbers are unchanged and only the code comment's status claim was corrected.
- Exported total **142 → 144** (+2: `zai/glm-5.3-flash`, `bigmodel/glm-5.3-flash`); no existing entries changed.

### v1.16.16 (2026-08-21)
- Add an **estimated 4K tier** to BytePlus Dreamina Seedance 2.5 (both entries: dated `-260628` + alias). ⚠️ **Not official** — the BytePlus 2.5 table has no 4K row, exactly like the domestic one. Mirrors the derivation used for the domestic estimate in v1.16.12: scale 2.5's 1080P by the 2.0 4K:1080P ratio, computed entirely inside the overseas USD price set so no FX or cross-catalogue mixing enters:
  - no video: `11.70 × (4.00 / 7.70) = 6.078` → **$6.08/M** → `output_cost_per_token_4k` 6.08e-06
  - with video: `7.00 × (2.40 / 4.70) = 3.574` → **$3.57/M** → `output_cost_per_token_4k_with_input_video` 3.57e-06
  - Sanity check recorded in code: the overseas/domestic premium on every *officially* priced 2.5 tier sits in **1.064–1.070**, while these estimates imply 1.091 and 1.041 — the spread comes from the domestic 4K estimate itself being rounded to whole CNY (39 / 24). Replace with the official rate once BytePlus publishes a 2.5 4K tier.
- Marked as an estimate in code and README, same as the domestic tier. Only the two 4K fields added per entry; no additions, no removals, no other price field touched (exported total stays **142**).

### v1.16.15 (2026-08-21)
- **LiteLLM upstream sync**, with every notable change verified against the vendor's own docs rather than taken on trust. Exported total **140 → 142**.
- **Regression fixed — the realtime allow-list had silently dropped out.** Upstream re-classified `gpt-realtime` and `gpt-4o-realtime-preview-2024-12-17` from `mode: "chat"` to a new `mode: "realtime"`; neither key was removed upstream, but `SUPPORTED_MODES` didn't list `realtime`, so both were discarded as `unsupported_mode`. Adds `realtime` to `SUPPORTED_MODES`, maps it to type **`language`** in `MODE_MAPPING` (an LLM interaction, same reasoning as `responses` — and it preserves the downstream contract, since these SKUs already exported as `language`), and gives it a `PRICE_FIELDS_BY_MODE` entry covering all four billing axes (text in/out, audio in/out) plus `input_cost_per_image`. Restores exactly the 2 allow-listed SKUs — the other 15 `realtime` keys upstream stay out via the existing `^gpt-realtime` global exclude.
- **`gpt-5.6` family context corrected back to 1,050,000.** Upstream regressed `max_input_tokens` to `922000` (that is GPT-5.5's input figure). `developers.openai.com/api/docs/models/gpt-5.6-{sol,terra,luna}` all state **1,050,000 context / 128,000 max output** — verified page by page on 2026-08-21 — so `OPENAI_SYNTH_DATA` now overlays it for `gpt-5.6`, `-sol`, `-terra`, `-luna`.
- **Upstream corrections accepted after verification:**
  - `claude-sonnet-4-6` `max_output_tokens` **64,000 → 128,000** — correct per the Legacy models table on platform.claude.com (Sonnet 4.6 max output 128k; it is also in the 300k Batches-API beta list). Upstream was previously wrong.
  - `gemini/gemini-3.1-flash-image` (+ its `-preview` sibling) input **$0.25 → $0.50**, output **$1.50 → $3.00** per M — a **real price increase**, confirmed against ai.google.dev/gemini-api/docs/pricing ("Input price $0.50 (text/image)", "Output price $3 (text and thinking)").
- **New models included (2):**
  - `gemini/gemini-3.7-flash` — Gemini 3.7 Flash, 1,048,576 ctx / 65,536 out, $0.75 / $3.75 per M
  - `gpt-5.6-cyber` — GPT-5.6 Cyber, 400,000 ctx / 128,000 out, $12.50 / $75 per M (cached $1.25, cache write $15.625). Part of OpenAI's Daybreak program (`daybreak-red-latest` aliases to it); all four figures and the 400K context match developers.openai.com exactly. No long-context tier, which is why its context differs from the rest of the 5.6 family.
- **New models deliberately excluded (4)** — scope decisions, not data problems; each is present and correctly priced upstream:
  - `gpt-transcribe`, `gpt-live-transcribe` — full-fat OpenAI ASR. OpenAI dropped the `4o` infix in this generation, so these arrive as bare keys no existing pattern catches. Excluded for the same **narrow product scope** reason already documented for `gpt-4o-transcribe` / `gpt-4o-transcribe-diarize`; `gpt-4o-mini-transcribe` remains the sanctioned ASR SKU.
  - `gemini/gemini-3.1-flash-tts-preview`, `gemini/gemini-3.5-live-translate-preview` — non-conversational Gemini modalities. The Google scope is Gemini 2.5+ chat, Gemini Embedding, and `gemini-*-image*`; audio is not in it. These reach the filter only because the `^gemini/gemini-[3-9].*-preview$` include pattern (written to admit 3.x *chat* previews) is broader than its intent. Joins the existing `gemini/gemini-3.1-flash-live-preview` special-purpose exclusion.
- No entries removed. `stats.passed == len(filter_all_models) == 142` holds; DeepSeek peak pricing and the 8 BytePlus SKUs are unaffected.

### v1.16.14 (2026-08-21)
- Add **BytePlus (ByteDance Ark overseas)** as a provider with the **Dreamina Seedance** video family — 8 SKUs, the overseas counterpart to the domestic `volcengine/doubao-seedance-*` set. Source: [docs.byteplus.com/en/docs/ModelArk/1544106](https://docs.byteplus.com/en/docs/ModelArk/1544106) (same doc ID as the domestic page, different tariff).
  - `PROVIDERS` + `PROVIDER_MAPPING` gain `byteplus`; `BYTEPLUS_ALLOWED_KEYS` reverse-whitelists 4 dated IDs (`dreamina-seedance-2-5-260628`, `-2-0-260128`, `-2-0-fast-260128`, `-2-0-mini-260615`) plus their 4 date-less aliases
  - `BYTEPLUS_SYNTH_DATA` + `apply_byteplus_synth` inject all 8 wholesale — LiteLLM upstream carries **no** Seedance keys at all (verified 2026-08-21: zero `/seedance/i` matches), domestic or overseas
  - **USD-native pricing.** New `_usd_per_m_to_usd_per_token()` helper (plain `/1e6`, same 4-sig-fig rounding) keeps the vendor's own USD/M figures readable in the tariff table. These are **not** the domestic CNY prices run through the FX rate — overseas list prices sit ~6–8% higher (2.0 480P/720P: $7.00 vs domestic 46 CNY → $6.571), so they are independent SKUs with no mirror mapping. List prices, USD/M, no-video / with-video: 2.5 — 480P/720P **10.70 / 6.40**, 1080P **11.70 / 7.00**; 2.0 — 480P/720P **7.00 / 4.30**, 1080P **7.70 / 4.70**, 4K **4.00 / 2.40**; 2.0 Fast — **5.60 / 3.30**; 2.0 Mini — **3.50 / 2.10**
  - **List price, not the promo price.** BytePlus limited-time campaigns ([2630943](https://docs.byteplus.com/en/docs/ModelArk/2630943)) discount 2.5 1080P to 72% (until 2026-09-17), 2.0 Fast to 75% and 2.0 Mini to 40% (until 2026-09-07), where *"N% of list"* means pay N%. Those discounts are conditional (pay-as-you-go only, resource packs excluded, needs balance or AI Savings Plan ≥ USD 30), so list is the canonical value — it never under-bills and needs no revert on expiry
  - `format_model_name` emits **`Dreamina Seedance 2.5`** / `Dreamina Seedance 2.0 Fast` — brand with a **space**, matching docs.byteplus.com, deliberately unlike Volcengine's hyphenated `Doubao-Seedance` (per-vendor official naming, v1.16.2)
  - Confirms the v1.16.12 call that the domestic Seedance **2.5 4K** tier is an estimate: the overseas table prices 4K for 2.0 but has no 4K row for 2.5 either
  - Note: the date-less aliases are a **catalogue convention of this project**, not vendor-registered IDs — verified 2026-08-21 that neither BytePlus's Model list ([1330310](https://docs.byteplus.com/en/docs/ModelArk/1330310)) nor Volcengine's domestic equivalent publishes non-dated Seedance IDs. Alias and dated twin carry identical pricing
  - Exported total **132 → 140** (+8); no existing entries changed. Also corrected the ecloud_aicc mirror count in the provider list (7 → 8)

### v1.16.13 (2026-08-20)
- **DeepSeek V4 price update** (api-docs.deepseek.com/quick_start/pricing). The official table now quotes CNY/M split into peak / off-peak windows (off-peak = exactly half of peak; peak is Beijing-time 09:00–12:00 and 14:00–18:00). LiteLLM has no time-of-day price axis, so `DEEPSEEK_SYNTH_DATA` carries the **peak** rate — the ceiling, so we never under-bill:
  - `deepseek/deepseek-v4-flash` — cache-miss input **3.0 CNY/M** → `input_cost_per_token` 4.286e-07, cache-hit input **0.10 CNY/M** → `cache_read_input_token_cost` / `input_cost_per_token_cache_hit` 1.429e-08, output **9.0 CNY/M** → `output_cost_per_token` 1.286e-06
  - `deepseek/deepseek-v4-pro` — cache-miss input **9.0 CNY/M** → 1.286e-06, cache-hit input **0.30 CNY/M** → 4.286e-08, output **27.0 CNY/M** → 3.857e-06
  - Converted at the policy FX rate `1 USD = 7.0 CNY` via `_cny_per_m_to_usd_per_token`, 4 sig figs (reversible back to the source CNY). Cache writes stay free (`cache_creation_input_token_cost` 0.0)
  - Renamed the FX constant `_VOLCENGINE_FX_RATE` → `_CNY_USD_FX_RATE`: it is now shared by two CNY-quoted vendors (Seedance, DeepSeek). Same value, single use site, no behaviour change
- Net: pricing-only change to 2 SKUs; context (1M), max output (384K), capabilities, and exported total (132) unchanged.

### v1.16.12 (2026-08-19)
- Add an **estimated 4K tier** to Doubao Seedance 2.5 (all 6 entries: dated + alias × volcengine / new-api / ecloud_aicc). ⚠️ **Not official** — the Volcengine 2.5 table has no 4K row. Derived from 2.5's 1080P scaled by the 2.0 4K:1080P ratio (~0.51×): 无视频 **39 CNY/M** → `output_cost_per_token_4k` 5.571e-06, 含视频 **24 CNY/M** → `output_cost_per_token_4k_with_input_video` 3.429e-06 (USD @ 7.0 FX). Marked as an estimate in code; replace with the official rate when Volcengine publishes a 2.5 4K tier. Only the two 4K fields added per entry; no other changes.

### v1.16.11 (2026-08-14)
- **Doubao Seedance 2.5 price update — 1080P tier added** (docs.volcengine.com/docs/82379/2191775). The 480P/720P rates are unchanged (70 / 42 CNY/M no-video / with-video); the table now also lists 1080P: **无视频输入 0.077 元/千 = 77 CNY/M** → `output_cost_per_token_1080p` 1.1e-05, **含视频输入 0.046 元/千 = 46 CNY/M** → `output_cost_per_token_1080p_with_input_video` 6.571e-06 (USD @ 7.0 FX). Applied to all 6 Seedance 2.5 entries (dated + alias × volcengine / new-api / ecloud_aicc); only the two new 1080P fields added per entry. Also corrected the README Seedance counts to 8 (the dated `-260628` ID from #10 wasn't reflected in the docs).

### v1.16.10 (2026-08-14)
- Pre-stage **GLM-5.3** (`zai/glm-5.3` + `bigmodel/glm-5.3`). GLM-5.3 is not yet officially released (z.ai still lists GLM-5.2 as flagship), so its config and price **deliberately mirror GLM-5.2** per request: input **$1.4** / output **$4.4** / cached **$0.26** per M, 1M context. bigmodel price is mirrored from the `zai/glm-5.3` sibling via `apply_bigmodel_synth`. Update once z.ai publishes official GLM-5.3 pricing. Exported total **130 → 132** (+2); no existing entries changed.

### v1.16.9 (2026-08-10)
- Add **Doubao Seedance 2.5** video model (`volcengine/doubao-seedance-2-5`) + its `new-api` / `ecloud_aicc` mirrors. Source: docs.volcengine.com/docs/82379/2191775 (Tokens 抵扣规则). 480P/720P only (no 1080p/4k tier), two input scenarios:
  - no-input-video (文生视频): **70 CNY / 1M tokens** → `output_cost_per_token` 1e-05 (USD @ 7.0 FX).
  - with-input-video (图生视频): **42 CNY / 1M tokens** → `output_cost_per_token_with_input_video` 6e-06.
- Renders as `Doubao-Seedance 2.5`. Whitelist + `VOLCENGINE_SYNTH_DATA` + both mirror maps updated. Date-less alias only — no dated snapshot ID / fast / mini variant published for 2.5 yet. Exported total **124 → 127** (+3); no existing entries changed.

### v1.16.8 (2026-07-31)
- **GPT-5.6 Luna −80%, GPT-5.6 Terra −20%** price cut (OpenAI, effective 2026-07-31; developers.openai.com/api/docs/pricing). Every cost field across all tiers (standard / flex / batch / priority × short / long context) rescaled by the announced factor — verified field-by-field against the official page:
  - `gpt-5.6-terra` ×0.80 — standard $2.50 / $15 / $0.25 → **$2.00 / $12 / $0.20**.
  - `gpt-5.6-luna` ×0.20 — standard $1.00 / $6 / $0.10 → **$0.20 / $1.20 / $0.02**.
- `gpt-5.6-sol` and the `gpt-5.6` base alias unchanged ($5 / $30 / $0.50). No other OpenAI models changed (all still match the official page). `OPENAI_SYNTH_DATA` flex-long-context overlays for terra/luna updated to match. Only 2 entries changed; no additions.

### v1.16.7 (2026-07-30)
- Add Moonshot **Kimi K2.7 Code** (`moonshot/kimi-k2.7-code`) and **Kimi K2.7 Code HighSpeed** (`moonshot/kimi-k2.7-code-highspeed`) — completes the deferral noted in v1.16.6 now that official prices are confirmed (platform.kimi.ai chat-k2.7-code pricing page). Both 256K (262,144) context, text/image/video input, thinking, ToolCalls, JSON Mode:
  - Kimi K2.7 Code — **$0.95 in / $4.00 out** per M, cache-hit **$0.19**.
  - Kimi K2.7 Code HighSpeed — **$1.90 in / $8.00 out** per M, cache-hit **$0.38**.
- `raw_data.supports_reasoning: true` on both; `format_model_name` renders `HighSpeed` with the official camel-case. Exported total **122 → 124** (+2); no existing entries changed.

### v1.16.6 (2026-07-30)
- Add **Moonshot (Kimi)** as a supported provider (reverse-whitelist `MOONSHOT_ALLOWED_KEYS`), with **Kimi K3** (`moonshot/kimi-k3`). Prices verified against platform.kimi.ai/docs/pricing/chat-k3: **$3 / $15 per M** input / output, cache-hit **$0.30**, 1M context. `raw_data.supports_reasoning: true` (so the downstream mock emits reasoning tokens). Exported total **121 → 122** (+1); no existing entries changed.
- New `MOONSHOT_SYNTH_DATA` + `apply_moonshot_synth` injector (wholesale-inject, not yet on LiteLLM upstream) wired into `filter_all_models` / `get_filter_stats`; `PROVIDERS` / `PROVIDER_MAPPING` / `PROVIDER_EXCLUSION_RULES` register `moonshot`; `format_model_name` renders `moonshot/kimi-k3` → `Kimi K3`.
- Kimi K2.7-code / K2.7-code-highspeed **not added** — pricing not verifiable on platform.kimi.ai (chat-k2.7-code page lists 256K context + a highspeed variant but no per-token rates). Add once an official price source is confirmed.

### v1.16.5 (2026-07-28)
- Add standalone OpenAI **TTS** models `tts-1` and `tts-1-hd` to the audio allow-list. Character-billed: `tts-1` **$15 / 1M chars** (`output_cost_per_character` 1.5e-05), `tts-1-hd` **$30 / 1M chars** (3e-05); source openai.com. Exported total **119 → 121** (+2); no existing entries changed.
- `PRICE_FIELDS_BY_MODE["audio_speech"]` now also accepts `input_cost_per_character` / `output_cost_per_character` (previously per-token / per-second only), so per-character TTS models are not zero-price dropped.
- `apply_openai_synth` upgraded to inject-when-absent / overlay-when-present (mirrors the anthropic/google injectors); `INCLUDE_PATTERNS` allows `^tts-1$` / `^tts-1-hd$`; `format_model_name` renders `tts-1` / `tts-1-hd` as their lowercase id.
- Correct `gpt-4o-mini-tts` **text input price** 2.5e-06 → **6e-07 ($0.60 / 1M)** to match OpenAI's official rate (developers.openai.com); upstream carried the Azure/aggregator $2.50 figure. Audio output ($12 / 1M, `output_cost_per_audio_token`) was already correct. OpenAI has marked the model deprecated but it is still available.

### v1.16.4 (2026-07-25)
- Include **Claude Mythos 5** (`claude-mythos-5`) — supersedes the v1.16.3 note that excluded it. Project Glasswing limited-availability sibling of Fable 5 (defensive-cyber); same specs, pricing, and API surface as Fable 5: **$10 / $50 per M** input / output, cache-read $1, 5m write $12.50, 1h write $20, 1M ctx, 128K out. Prices verified against the platform.claude.com pricing table. Injected wholesale via `ANTHROPIC_SYNTH_DATA`. Exported total **118 → 119** (+1); no existing entries changed.

### v1.16.3 (2026-07-25)
- Sync **newly released Claude and Gemini models** from vendor docs (not yet on BerriAI upstream) via wholesale-inject synth entries. Exported total **114 → 118** (+4); no existing entries changed.
  - **Claude Opus 5** (`claude-opus-5`) — current flagship per platform.claude.com: $5 / $25 per M input / output, cache-read $0.50, 1M ctx, 128K max output; same request surface as Opus 4.8. Injected via `ANTHROPIC_SYNTH_DATA` (now inject-when-absent / overlay-when-present).
  - **Gemini 3.6 Flash** (`gemini/gemini-3.6-flash`) — $1.50 / $7.50 per M, cache $0.15.
  - **Gemini 3.5 Flash-Lite** (`gemini/gemini-3.5-flash-lite`) — $0.30 / $2.50 per M, cache $0.03.
  - **Gemini 3.1 Flash-Lite Image** / Nano Banana 2 Lite (`gemini/gemini-3.1-flash-lite-image`) — image model: $0.25 in / $1.50 out text per M; images $30/M tokens ($0.0336/image).
- New `GOOGLE_SYNTH_DATA` + `apply_google_synth` injector wired into `filter_all_models` / `get_filter_stats` (first Google synth channel).
- Prices sourced from platform.claude.com and ai.google.dev/gemini-api/docs/pricing; context windows mirror the same-generation sibling (the pricing pages omit them). **Claude Mythos 5** is intentionally excluded — it is Project Glasswing invitation-only, not GA.

### v1.16.2 (2026-07-21)
- Align **all friendly names to each provider's own official naming** (not a single house style). `format_model_name` per-provider branches updated; 50 friendly names change, no other fields.
  - **Anthropic** — variant-first order per platform.claude.com: `Claude {ver} {Variant}` → **`Claude {Variant} {ver}`** (`Claude Sonnet 5`, `Claude Opus 4.7`, `Claude Haiku 4.5`). Dated snapshots now carry **no date suffix** — they share the base display name (`claude-sonnet-4-5-20250929` → `Claude Sonnet 4.5`). (Claude 3 used version-first; Anthropic switched the order at Claude 4.)
  - **OpenAI** — per openai.com: size suffixes `mini` / `nano` lowercase (`GPT-5 mini`, `GPT-5.4 nano`, `GPT-4o mini`); o-series shown as its lowercase id (`o3-mini`, `o4-mini`); `text-embedding-3-*` shown as the lowercase id; `gpt-5.3-codex` → **`GPT-5.3-Codex`** (hyphenated); dated realtime preview drops the snapshot (`gpt-4o-realtime-preview-2024-12-17` → **`GPT-4o Realtime`**, also fixing a date-split bug).
  - **Google** — per ai.google.dev: **`Flash-Lite`** hyphenated (was `Flash Lite`); **`Gemini Embedding 2`** (was lowercase `embedding`).
  - **Volcengine / new-api / ecloud_aicc** — Seedance now carries the official **`Doubao-`** brand prefix: `Seedance 2.0` → **`Doubao-Seedance 2.0`** (dated `-YYMMDD` still stripped).
  - **z.ai / bigmodel (GLM)** and **DeepSeek** — already matched their vendors' naming; unchanged.
- Net: friendly-name display only; no pricing, context, or capability fields touched.

### v1.16.1 (2026-07-15)
- Overlay **OpenAI-authoritative GPT-5 pricing** via new `OPENAI_SYNTH_DATA` + `apply_openai_synth` (chained at the head of the synth chain). BerriAI/main trailed OpenAI's July 2026 GPT-5 refresh, so the officially-published numbers are overlaid on top. Verified field-by-field against `developers.openai.com/api/docs/pricing` (Standard / Batch / Flex / Priority tabs):
  - `gpt-5.5` **priority tier** corrected: `$10 / $1 / $60` → **`$12.50 / $1.25 / $75`** per M (input / cached-read / output)
  - `gpt-5.4-mini` & `gpt-5.4-nano` are **short-context only**: `max_input_tokens` `1,050,000` → **`272,000`**; plus the batch cached-read rate absent upstream
  - `gpt-5.6` / `gpt-5.6-sol` / `gpt-5.6-terra` / `gpt-5.6-luna` gain the **flex long-context (>272K) tier** (4 fields each)
  - `gpt-5.4` cached-read flex stays **`1.3e-07` ($0.13)** — that is OpenAI's own published figure (Flex/Batch tabs), not a rounding artefact
  - Backfill `supports_service_tier` and `regional_processing_uplift_multiplier_{eu,us}` where missing
- Overlay is **purely additive** (`{**existing, **synth}`) — richer upstream fields the project already carries (e.g. the `/v1/batch` endpoint on the 5.6 family) are preserved
- Net: no model-count change (114 total); pricing-only corrections to 13 GPT-5 SKUs

### v1.16.0 (2026-07-10)
- Add **ecloud_aicc** as the ninth supported provider — a second aggregator mirror alongside new-api (same mechanic, distinct namespace)
- `ECLOUD_AICC_ALLOWED_KEYS` reverse-whitelists 6 Seedance SKUs (standard / Fast / Mini × {dated official ID, date-less alias}), all mirrored from `volcengine/doubao-seedance-*`
- `ECLOUD_AICC_MIRROR_SOURCES` declares each mirror's source key; `apply_ecloud_aicc_synth` chained at the tail of the synth chain (after new-api synth) so sources are already populated
- Friendly-name Seedance branch generalised from 2-prefix to 3-prefix coverage (`volcengine/` | `new-api/` | `ecloud_aicc/`)
- Net effect: exported total 108 → 114 (+6 ecloud_aicc mirrors); no changes to existing providers
- Underscore-in-name is intentional (matches the ecloud_aicc gateway's own identifier spelling)

### v1.15.2 (2026-07-10)
- Sync **GPT-5.6 family** — 4 SKUs now flow through the existing openai whitelist with no rule changes:
  - `gpt-5.6` → `GPT-5.6` ($5 / $30 / $0.50 per M input / output / cache-read, 1M ctx, 128K max output)
  - `gpt-5.6-terra` → `GPT-5.6 Terra` ($2.5 / $15 / $0.25 per M, 1M ctx)
  - `gpt-5.6-luna` → `GPT-5.6 Luna` ($1 / $6 / $0.10 per M, 1M ctx)
  - `gpt-5.6-sol` → `GPT-5.6 Sol` ($5 / $30 / $0.50 per M, 1M ctx)
- All four are `mode=chat`, reasoning + vision + function-calling capable; served on `/v1/chat/completions`, `/v1/batch`, and `/v1/responses` per upstream
- Net: openai/language 24 → 28

### v1.15.1 (2026-07-08)
- Trim IEEE-754 float noise on Volcengine (and mirrored new-api) Seedance prices — all `output_cost_per_token[_<res>][_with_input_video]` fields now render as **4 significant digits** (e.g. `6.571e-06`) instead of the 15-digit division tails (`6.571428571428571e-06`)
- Reintroduce `_cny_per_m_to_usd_per_token(cny_per_m, sig=4)` helper (previously dropped in v1.9.0 when bigmodel switched to mirroring zai); `_VOLCENGINE_FX_RATE = 7.0` module constant makes the FX policy explicit
- Source CNY tariff values (`46`, `28`, `51`, ...) now visible directly in `VOLCENGINE_SYNTH_DATA` as helper arguments — reversible via `round(usd × 7.0 × 10⁶)`
- No pricing changes; new-api mirrors automatically inherit the cleaner values

### v1.15.0 (2026-07-07)
- Add **new-api** as the eighth supported provider — an **aggregator mirror**: `new-api/<sku>` entries are full copies of authoritative `<vendor>/<sku>` records with only `litellm_provider` re-labelled
- `NEWAPI_ALLOWED_KEYS` reverse-whitelists the first 6 mirrored SKUs — the full Seedance 2.0 set (standard / Fast / Mini × {dated official ID, date-less alias}), sourced from `volcengine/doubao-seedance-*`
- `NEWAPI_MIRROR_SOURCES` declares the source key for each mirror. `apply_newapi_synth` runs at the **head** of the synth chain (after every other vendor synth) so sources are already populated when it runs
- No duplicated tariff bookkeeping — Volcengine price changes propagate to new-api automatically on the next sync
- `format_model_name` unified branch: `volcengine/*` and `new-api/*` both format as `Seedance 2.0` / `Seedance 2.0 Fast` / `Seedance 2.0 Mini` (dated `-YYMMDD` stripped)
- Distinguishes the catalogue-layer `new-api/` mirror provider from the LiteLLM routing-layer `volcengine_new_api` label (see README's `#### Volcengine` section closing note)

### v1.14.0 (2026-07-01)
- Support **GPT-4.1 lineage** (`gpt-4.1`, `gpt-4.1-mini`, `gpt-4.1-nano`) — un-narrow `^gpt-4` pattern back to `^gpt-4($|-turbo|-32k|-\d)` (drops the `|\.` clause added in v1.13.0)
- Add **`responses` mode** to `SUPPORTED_MODES` and `MODE_MAPPING["responses"] = "language"` (OpenAI `/v1/responses` endpoint — codex / pro / deep-research families)
- Support **`gpt-5.3-codex`** (`responses` mode); render friendly name as `GPT-5.3 Codex`
- Extend `EXCLUDE_MODEL_KEYS` with the 12 responses-mode SKUs outside the sanctioned allow-list: `gpt-5-codex`, `gpt-5-pro`, `gpt-5.1-codex{,-max,-mini}`, `gpt-5.2-{codex,pro}`, `gpt-5.4-pro`, `gpt-5.5-pro`, `o3-deep-research`, `o3-pro`, `o4-mini-deep-research`
- Net effect: openai/language 20 → 24 (+3 GPT-4.1 + 1 GPT-5.3 Codex); zero unintended `responses` leaks

### v1.13.0 (2026-07-01)
- Add curated OpenAI **audio / realtime allow-list** (7 SKUs): `gpt-4o`, `gpt-4o-mini`, `gpt-realtime`, `gpt-4o-realtime-preview-2024-12-17`, `gpt-4o-mini-transcribe`, `gpt-4o-mini-tts`, `whisper-1`
- New model type **`audio`** covering two modes:
  - `audio_speech` (TTS) — validates `input_cost_per_token` / `output_cost_per_token` / `output_cost_per_audio_token` / `output_cost_per_second`
  - `audio_transcription` (ASR) — validates `input_cost_per_second` / `input_cost_per_audio_token` / `input_cost_per_token` (whisper-1 is per-second only; gpt-4o-*-transcribe uses token fields)
- Narrow `PROVIDER_EXCLUSION_RULES["openai"]` `^gpt-4` pattern to `^gpt-4($|-turbo|-32k|-\d|\.)` so the GPT-4o family passes provider filter; legacy `gpt-4 / gpt-4-turbo / gpt-4-32k / gpt-4-YYYY-MM-DD` and the `gpt-4.1` minor lineage stay excluded
- Extend `INCLUDE_PATTERNS` with exact-match entries for the 7 SKUs — needed to bypass `-preview-` / `date_pattern` / `^gpt-realtime` global excludes on the dated realtime preview and the `gpt-realtime` bare key
- Explicit `EXCLUDE_MODEL_KEYS` entries for `gpt-4o-transcribe` / `gpt-4o-transcribe-diarize` (upstream audio-transcription SKUs outside the sanctioned whitelist)
- `format_model_name` OpenAI branch: `\d+o$` heads (e.g. `4o`) keep lowercase `o` per OpenAI brand (`GPT-4o`, `GPT-4o Mini`); non-numeric heads (`gpt-realtime`) render as `GPT Realtime` (space, no dash); `tts` / `asr` segment overrides upcase the branded abbreviations

### v1.12.0 (2026-07-01)
- Support **Claude Sonnet 5** (`claude-sonnet-5`, 1M context / 128K max output) — auto-flows through the existing Anthropic whitelist; no rule changes needed
- Support **Claude Fable 5** (`claude-fable-5`, 1M context) — non-core variant with $10 / $50 / $1 tariff, whitelisted via the same anthropic-prefix rule
- Add `_CORE_CLAUDE_VARIANTS = {opus, sonnet, haiku}` and fix `format_model_name` so major-only core keys render as `Claude {ver} {Variant}` (e.g. `claude-sonnet-5` → **Claude 5 Sonnet**, matching `Claude 4.5 Sonnet` pattern); non-core variants keep their capitalized fallback (`claude-fable-5` → `Claude Fable 5`)
- Add `ANTHROPIC_SYNTH_DATA` + `apply_anthropic_synth` (time-boxed intro-price overlay). Currently patches `claude-sonnet-5` with the introductory tariff ($2 / $10 / $0.20 / $2.50 per M) in effect through 2026-08-31 per [claude.com/pricing](https://claude.com/pricing). **Remove this overlay on 2026-09-01** so upstream flows through unchanged
- `apply_anthropic_synth` chained at the tail of both `filter_all_models` and `get_filter_stats` (stats remain consistent with export)

### v1.11.0 (2026-06-30)
- Add **Volcengine** as the seventh supported provider via reverse-whitelist (`VOLCENGINE_ALLOWED_KEYS`)
- First **video** model type — `SUPPORTED_MODES` gains `video_generation`; `MODE_MAPPING` adds `video_generation → video`
- 6 active Seedance 2.0 SKUs (standard / Fast / Mini × {dated official ID, date-less alias}) sourced from [volcengine.com/docs/82379/1544106](https://www.volcengine.com/docs/82379/1544106)
- **Currency: USD/token** via the standard `output_cost_per_token[_<res>][_with_input_video]` family. Top-level `output_cost_per_token` carries the base 720p / no-input-video tier; resolution-suffixed (`_1080p`, `_4k`) and v2v-suffixed (`_with_input_video`) variants flow through under `raw_data`. The underlying CNY tariff is converted at a policy rate of `1 USD = 7.0 CNY` (the same fixed rate downstream billing uses)
- `PRICE_FIELDS_BY_MODE["video_generation"]` validates against the six USD tiers (720p / 1080p / 4K × {with, without} input video); any one non-zero tier passes the zero-price filter
- `format_model_name` volcengine branch outputs `Seedance 2.0` / `Seedance 2.0 Fast` / `Seedance 2.0 Mini` (strips the `-YYMMDD` version stamp)
- `is_default_available = false` for all video SKUs (same default-deny rule as image)
- `volcengine_new_api` (a LiteLLM routing-layer label for new-api relay deployments) is intentionally **not** a separate provider — the model catalogue exposes a single `volcengine/doubao-seedance-*` entry regardless of how deployments reach it

### v1.10.0 (2026-06-30)
- Add **DeepSeek** as the sixth supported provider via reverse-whitelist (`DEEPSEEK_ALLOWED_KEYS`)
- 2 active SKUs from [api-docs.deepseek.com/quick_start/pricing](https://api-docs.deepseek.com/quick_start/pricing/): `deepseek/deepseek-v4-flash`, `deepseek/deepseek-v4-pro`
- `DEEPSEEK_SYNTH_DATA` overlays `max_output_tokens=384000` (LiteLLM upstream reports `8192`; all other fields come from upstream unchanged)
- `format_model_name` deepseek branch outputs branded `DeepSeek-V4-Flash` / `DeepSeek-V4-Pro`
- `apply_deepseek_synth()` runs at the entry of both `filter_all_models` and `get_filter_stats` (stats remain consistent with export)
- Exclude `deepseek-chat` / `deepseek-reasoner` (scheduled deprecation 2026-07-24, currently V4-Flash aliases), `deepseek-v3` / `v3.2` / `r1` / `coder` (superseded, no longer on official pricing), and all bare-key forms

### v1.9.0 (2026-06-24)
- **Bigmodel pricing now mirrors z.ai international (USD)** 1:1 — `bigmodel/*` SKUs no longer derive prices from `bigmodel.cn` RMB tariffs
- Remove `CNY_USD_RATE` constant and `_cny_per_m_to_usd_per_token` helper (no longer used)
- Strip `input_cost_per_token` / `output_cost_per_token` / `cache_read_input_token_cost` from `BIGMODEL_SYNTH_DATA` entries; metadata-only entries remain
- `apply_bigmodel_synth` now copies price fields from the sibling `zai/<sku>` (after `apply_zai_synth` has merged z.ai overlays + LiteLLM upstream)
- Bigmodel SKUs without a sibling zai entry drop out via the zero-price filter, surfacing gaps explicitly

### v1.8.0 (2026-06-17)
- Add **GLM-5.2** on both `zai/` (international USD) and `bigmodel/` (domestic CNY) namespaces
- GLM-5.2 introduces **1M context** (`max_input_tokens: 1_000_000`) — first SKU in the GLM family with a 1M window
- z.ai pricing matches GLM-5.1 exactly (input $1.4 / output $4.4 / cached $0.26 per M tokens); bigmodel.cn uses single-tier pricing for 5.2 (input ¥8 / output ¥28 / cache_read ¥2), no tier compression needed
- Pre-staged on both sides (LiteLLM upstream not yet carrying 5.2); SYNTH_DATA injects wholesale

### v1.7.0 (2026-06-16)
- Add **Bigmodel (智谱开放平台)** as the fifth supported provider via reverse-whitelist (`BIGMODEL_ALLOWED_KEYS`)
- 10 `bigmodel/glm-*` SKUs sourced from [bigmodel.cn/pricing](https://www.bigmodel.cn/pricing) (snapshot 2026-06-16): GLM-5, GLM-5-Turbo, GLM-5.1, GLM-5V-Turbo, GLM-4.7, GLM-4.7-FlashX, GLM-4.6V, GLM-4.6V-FlashX, GLM-4.5-Air, GLM-4.5V
- Bigmodel's tiered pricing compressed to **longest-input tier** per SKU as conservative upper-bound; RMB→USD at fixed `CNY_USD_RATE = 6.78`
- `zai/` and `bigmodel/` coexist: same GLM models, distinct platform pricing (USD vs RMB-derived). Downstream consumers pick the namespace matching their gateway
- Generalise vision detection regex (`_GLM_VISION_KEY`) and `format_model_name` GLM branch to cover both `zai/` and `bigmodel/`
- `apply_bigmodel_synth()` runs at the entry of both `filter_all_models` and `get_filter_stats` (stats remain consistent with export)
- Exclude bigmodel SKUs without public API token pricing: `bigmodel/glm-4.6`, `bigmodel/glm-4.5`, `bigmodel/glm-4.5-x`, `bigmodel/glm-4.5-airx`, `bigmodel/glm-4-32b-0414-128k`, `bigmodel/glm-ocr` (these only appear under private-instance GPU/day rates on bigmodel.cn)

### v1.6.0 (2026-06-13)
- Export `cache_read_input_token_cost` field (cached input pricing per token)
- Overlay z.ai-authoritative cached input pricing for `zai/glm-4.5` family + `zai/glm-4.5v` (upstream missed these)
- `zai/glm-4-32b-0414-128k` and `zai/glm-ocr` correctly export `null` cache cost (z.ai shows no cache pricing)

### v1.5.0 (2026-06-13)
- Add `ZAI_SYNTH_DATA` overlay — z.ai becomes the source of truth for whitelisted GLM SKUs
- Synthesise full data (context, max output, pricing, capabilities) for 7 pre-staged SKUs from [docs.z.ai/guides/overview](https://docs.z.ai/guides/overview/overview): GLM-5.1, GLM-5-Turbo, GLM-4.7-FlashX, GLM-5V-Turbo, GLM-4.6V, GLM-4.6V-FlashX, GLM-OCR
- Override `zai/glm-4.5v` context to 64K (LiteLLM reports 128K, z.ai overview lists 64K)
- `apply_zai_synth()` runs at the entry of both `filter_all_models` and `get_filter_stats` (stats remain consistent with export)

### v1.4.0 (2026-06-13)
- Add **Z.AI (GLM)** as the fourth supported provider via reverse-whitelist (`ZAI_ALLOWED_KEYS`)
- Whitelist GLM-4.5 family (Air/AirX/X/V/32B), GLM-4.6, GLM-4.7, GLM-5
- Pre-stage upcoming SKUs from [docs.z.ai pricing](https://docs.z.ai/guides/overview/pricing) (GLM-5.1, GLM-5-Turbo, GLM-4.7-FlashX, GLM-5V-Turbo, GLM-4.6V, GLM-4.6V-FlashX, GLM-OCR) — activate automatically when LiteLLM publishes them
- Auto-infer `supports_vision=true` for `zai/glm-*v` and `zai/glm-ocr` keys
- Friendly-name formatting (`GLM-4.5-Air`, `GLM-4.5V`, `GLM-4.5-AirX`, `GLM-OCR`)
- Exclude `zai/glm-5-code` (not on z.ai official pricing page) and all other-gateway GLM listings
- Fix `filter_models.py` crash on `max_input_tokens=None` (image SKUs)
- `--provider` choices now derived from `PROVIDER_MAPPING` (no hardcoded list)

### v1.3.0 (2026-05-20)
- Support `image_generation` mode with mode-aware price validation
- Include `gpt-image-*` (OpenAI) and `gemini-*-image*` (Gemini) series
- Exclude size/quality variants (`low/`, `high/`, `hd/`, `1024-x-1024/`, etc.)
- Exclude `dall-e-*`, `chatgpt-image-*`, `imagen-*`, `flash-exp-image` variants
- Set `is_default_available=false` for all image models
- Refactor exclusion logic into `should_exclude_with_reason` single source of truth
- Fix stats `passed` count to match exported model count exactly

### v1.2.0 (2026-05-19)
- Allow claude dated snapshots with version ≥ 4.5 (e.g. `claude-sonnet-4-5-20250929`)
- Format dated snapshot friendly names as `Claude 4.5 Sonnet 20250929`
- Sync Claude 4.7 Opus, GPT-5.5, Gemini Embedding 2

### v1.1.0 (2026-03-12)
- Add `is_default_available` field to model output
- Implement default availability rules for OpenAI o series and chat series
- Update documentation with field explanation and examples

### v1.0.0 (2026-03-12)
- Initial release
- Support for OpenAI, Anthropic, and Google providers
- Comprehensive filtering rules
- JSON export functionality
