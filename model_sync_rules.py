#!/usr/bin/env python3
"""
Model Sync Rules Configuration

Defines filtering and mapping rules for syncing models from LiteLLM data source
https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json
"""

from __future__ import annotations

import math
import re
from typing import Any, Callable


# CNY→USD FX policy (fixed, not live): 1 USD = 7.0 CNY. Downstream billing
# uses the same fixed rate; change both together if the policy rate is
# repegged. Applies to the one remaining
# CNY-quoted vendor tariff in this file: Volcengine Seedance.
#
# Only route a vendor through here when it publishes CNY *and no USD book*.
# If the vendor publishes its own USD price, store that verbatim — vendor
# FX rates differ from our policy rate (DeepSeek's implied rate is 6.818),
# so deriving silently mis-bills. See DashScope and BytePlus, both
# USD-native, and the retired DeepSeek overlay.
_CNY_USD_FX_RATE = 7.0


def _cny_per_m_to_usd_per_token(cny_per_m: float, sig: int = 4) -> float:
    """Convert CNY per million tokens → USD per token, rounded to ``sig`` sig figs.

    Vendors billing in RMB (Volcengine Seedance) quote CNY/M. The
    raw division produces IEEE-754 float tails (46/7e6 →
    6.571428571428571e-06) that read as false precision in JSON. Rounding
    to 4 significant digits keeps the source CNY reversible
    (round(val * FX * 1e6) recovers the source CNY value) while shedding
    the noise. Matches the precision the LiteLLM upstream uses for its
    own USD prices (3–4 sig figs).
    """
    raw = cny_per_m / (_CNY_USD_FX_RATE * 1_000_000)
    if raw == 0:
        return 0.0
    digits = sig - int(math.floor(math.log10(abs(raw)))) - 1
    return round(raw, digits)


def _cny_per_image_to_usd_per_image(cny_per_image: float) -> float:
    """Convert CNY per image → USD per image at the policy FX rate, EXACTLY.

    Volcengine's Seedream image models are billed per generated image in CNY
    (元/张) rather than per token, so they need their own converter.

    Unlike the per-token helpers this one does NOT round. These values are
    compared field-by-field against the downstream billing price table,
    which stores the unrounded quotient. A 4-sig-fig copy here would differ
    from it in the 5th digit and turn every future
    reconciliation into a "is 0.08571 the same number as 0.085714…?"
    argument. Exact division makes the two tables byte-comparable.
    """
    return cny_per_image / _CNY_USD_FX_RATE


# Seedream record templates. Each alias/dated pair shares ONE object, so a
# price can only be written once: the 11 whitelisted Seedream keys are really
# 4 distinct tariffs, and hand-copying them 11 times is exactly how an alias
# and its dated twin drift apart.
#
# Key names follow the per-image Seedream cost calculator that reads them
# downstream; the meaning of each key is defined by that reader.
_SEEDREAM_ENDPOINTS = ["/v1/images/generations", "/v1/images/edits"]
_SEEDREAM_SOURCE = "https://www.volcengine.com/docs/82379/1544106?lang=zh"

_SEEDREAM_PRO: dict[str, Any] = {
    "litellm_provider": "volcengine",
    "mode": "image_generation",
    "source": _SEEDREAM_SOURCE,
    "supported_endpoints": _SEEDREAM_ENDPOINTS,
    # Marginal rate: the first reference image is free, ¥0.02 from the 2nd.
    "input_cost_per_image": _cny_per_image_to_usd_per_image(0.02),
    # Fallback band, read only when no banded key matches. The downstream
    # price table puts the <=1.5K single-image price here; keep them equal.
    "output_cost_per_image": _cny_per_image_to_usd_per_image(0.30),
    "output_cost_per_image_1_5k_and_below": _cny_per_image_to_usd_per_image(0.30),
    "output_cost_per_image_above_1_5k": _cny_per_image_to_usd_per_image(0.60),
    "output_cost_per_image_layer_decomposition_1_5k_and_below": _cny_per_image_to_usd_per_image(0.15),
    "output_cost_per_image_layer_decomposition_above_1_5k": _cny_per_image_to_usd_per_image(0.30),
    "supports_vision": True,
}


def _seedream_flat(cny_per_image: float) -> dict[str, Any]:
    """A single-price Seedream SKU: one output rate, no bands, no input fee.

    These SKUs do not bill reference images, so they carry NO
    input_cost_per_image key at all — a 0.0 would be forwarded downstream as
    an override of a field the cost calculator does not define.
    """
    return {
        "litellm_provider": "volcengine",
        "mode": "image_generation",
        "source": _SEEDREAM_SOURCE,
        "supported_endpoints": _SEEDREAM_ENDPOINTS,
        "output_cost_per_image": _cny_per_image_to_usd_per_image(cny_per_image),
        "supports_vision": True,
    }


# Seedream 5.5 (pricing page updated 2026-11-12): EVERY reference image is
# billed (¥0.05, no free first image, so input_cost_per_image is exact here,
# not a marginal rate) and the output has three pixel bands, ≤2.61M px (1.5K)
# ¥0.13, 2.61M-4.63M px (2K) ¥0.23 and, added by 2026-12-01, 4.63M-8.30M px
# (up to 2880², "3K") ¥0.52. The page gives one price per band for both
# single-image and layer-decomposition requests, so the layer keys repeat the
# single-image bands instead of being left to the calculator's fallback.
#
# ⚠️ NEW KEY CONTRACT (2026-12-01): `..._above_2k` is the >4.63M px band, and
# `..._above_1_5k` now means the 2.61M-4.63M px band only. A downstream
# calculator that does not know `..._above_2k` yet bills >4.63M px images at
# the `..._above_1_5k` rate (under-bills, as before this key existed) until
# it learns the new key.
_SEEDREAM_5_5: dict[str, Any] = {
    "litellm_provider": "volcengine",
    "mode": "image_generation",
    "source": _SEEDREAM_SOURCE,
    "supported_endpoints": _SEEDREAM_ENDPOINTS,
    "input_cost_per_image": _cny_per_image_to_usd_per_image(0.05),
    "output_cost_per_image": _cny_per_image_to_usd_per_image(0.13),  # fallback = <=1.5K band
    "output_cost_per_image_1_5k_and_below": _cny_per_image_to_usd_per_image(0.13),
    "output_cost_per_image_above_1_5k": _cny_per_image_to_usd_per_image(0.23),
    "output_cost_per_image_above_2k": _cny_per_image_to_usd_per_image(0.52),
    "output_cost_per_image_layer_decomposition_1_5k_and_below": _cny_per_image_to_usd_per_image(0.13),
    "output_cost_per_image_layer_decomposition_above_1_5k": _cny_per_image_to_usd_per_image(0.23),
    "output_cost_per_image_layer_decomposition_above_2k": _cny_per_image_to_usd_per_image(0.52),
    "supports_vision": True,
}

_SEEDREAM_FLAT_012 = _seedream_flat(0.12)   # 5-0-flash
_SEEDREAM_FLAT_020 = _seedream_flat(0.20)   # 4-0

# BytePlus (overseas) Seedream. Independent USD-native SKUs, NOT the domestic
# CNY prices converted: the list prices are BytePlus's own (pricing page
# docs.byteplus.com/en/docs/ModelArk/1544106, 2026-11-11). Same key contract
# as the Volcengine templates above, so a BytePlus image cost calculator can
# read them unchanged. Added by decision (2026-11-11).
_BYTEPLUS_SEEDREAM_SOURCE = "https://docs.byteplus.com/en/docs/ModelArk/1544106"

_BYTEPLUS_SEEDREAM_PRO: dict[str, Any] = {
    "litellm_provider": "byteplus",
    "mode": "image_generation",
    "source": _BYTEPLUS_SEEDREAM_SOURCE,
    "supported_endpoints": _SEEDREAM_ENDPOINTS,
    # "First image: Free / From the second image: $0.003" — marginal rate.
    "input_cost_per_image": 0.003,
    "output_cost_per_image": 0.045,  # fallback = the <=1.5K single-image band
    "output_cost_per_image_1_5k_and_below": 0.045,
    "output_cost_per_image_above_1_5k": 0.09,
    "output_cost_per_image_layer_decomposition_1_5k_and_below": 0.0225,
    "output_cost_per_image_layer_decomposition_above_1_5k": 0.045,
    "supports_vision": True,
}


# dola-seedream-5-5-261028 (pricing page, read 2026-11-13): input image
# $0.008 each (every image), output 921,600 <= P <= 2,601,123.84 px $0.020 and
# up to 4,624,220.16 px $0.035 — the same two bands as Volcengine's ¥0.13 /
# ¥0.23, one price for single-image and layer decomposition alike. A third
# band, up to 2880² (8,294,400 px) $0.079, was listed by 2026-12-01; it uses
# the `..._above_2k` key (contract in the Volcengine Seedream 5.5 note).
_BYTEPLUS_SEEDREAM_5_5: dict[str, Any] = {
    "litellm_provider": "byteplus",
    "mode": "image_generation",
    "source": _BYTEPLUS_SEEDREAM_SOURCE,
    "supported_endpoints": _SEEDREAM_ENDPOINTS,
    "input_cost_per_image": 0.008,
    "output_cost_per_image": 0.02,  # fallback = the <=1.5K band
    "output_cost_per_image_1_5k_and_below": 0.02,
    "output_cost_per_image_above_1_5k": 0.035,
    "output_cost_per_image_above_2k": 0.079,
    "output_cost_per_image_layer_decomposition_1_5k_and_below": 0.02,
    "output_cost_per_image_layer_decomposition_above_1_5k": 0.035,
    "output_cost_per_image_layer_decomposition_above_2k": 0.079,
    "supports_vision": True,
}


def _byteplus_seedream_flat(usd_per_image: float) -> dict[str, Any]:
    """A single-price BytePlus Seedream SKU: input images free, no bands."""
    return {
        "litellm_provider": "byteplus",
        "mode": "image_generation",
        "source": _BYTEPLUS_SEEDREAM_SOURCE,
        "supported_endpoints": _SEEDREAM_ENDPOINTS,
        "output_cost_per_image": usd_per_image,
        "supports_vision": True,
    }


_BYTEPLUS_SEEDREAM_FLASH = _byteplus_seedream_flat(0.018)  # dola-seedream-5-0-flash
_BYTEPLUS_SEEDREAM_LITE = _byteplus_seedream_flat(0.035)   # seedream-5-0-lite
_BYTEPLUS_SEEDREAM_4_5 = _byteplus_seedream_flat(0.04)     # seedream-4-5
_BYTEPLUS_SEEDREAM_4_0 = _byteplus_seedream_flat(0.03)     # seedream-4-0


def _usd_per_m_to_usd_per_token(usd_per_m: float, sig: int = 4) -> float:
    """Convert USD per million tokens → USD per token, rounded to ``sig`` sig figs.

    For vendors that publish USD natively (BytePlus ModelArk) — no FX step, so
    this is a pure /1e6. Kept as a helper anyway so the tariff tables below can
    carry the vendor's own USD/M figure verbatim (10.70, 4.30) instead of
    hand-converted exponents, which are easy to typo and hard to diff against
    the pricing page. Rounding matches _cny_per_m_to_usd_per_token.
    """
    raw = usd_per_m / 1_000_000
    if raw == 0:
        return 0.0
    digits = sig - int(math.floor(math.log10(abs(raw)))) - 1
    return round(raw, digits)


class ModelSyncRules:
    """Model sync rules configuration and utilities."""

    # Supported providers list
    PROVIDERS = [
        "openai",
        "anthropic",
        "gemini",
        "zai",
        "bigmodel",
        "deepseek",
        "moonshot",
        "dashscope",
        "volcengine",
        "byteplus",
        "new-api",
        "ecloud_aicc",
        "typesafe",
    ]

    # Provider name mapping (lowercase for DB consistency)
    PROVIDER_MAPPING = {
        "openai": "openai",
        "anthropic": "anthropic",
        "gemini": "google",
        "zai": "zai",
        "bigmodel": "bigmodel",
        "deepseek": "deepseek",
        "moonshot": "moonshot",
        "dashscope": "dashscope",
        "volcengine": "volcengine",
        "byteplus": "byteplus",
        "new-api": "new-api",
        "ecloud_aicc": "ecloud_aicc",
        "typesafe": "typesafe",
    }

    # TypeSafe whitelist — Jev, the "System One" decision model, served on
    # POST /v1/systemone. Source: docs.typesafe.ai/models — "$42 / $0.042
    # per Btok / Mtok … You pay per input token. Output tokens are free."
    # Jev 1.14 (jev-1.14.0, 2026-10-14) is the newest release; 1.13 is still
    # listed as current. jev-latest and jev-preview are aliases that both
    # point to jev-1.14.0 today ("There is no preview build available right
    # now"). Upstream's prices match the page.
    TYPESAFE_ALLOWED_KEYS = frozenset({
        "typesafe/jev-1.13.0",
        "typesafe/jev-1.14.0",
        "typesafe/jev-latest",
        "typesafe/jev-preview",
        # Not TypeSafe SKUs: open-weight Decision 3.0 models, self-hosted and
        # served on POST /v1/systemone. See ARTICULM_D3_SYNTH_DATA.
        "typesafe/articulm-d3-mini",
        "typesafe/articulm-d3-flash",
    })

    # TypeSafe capability overlay. docs.typesafe.ai/models (2026-11-14) lists
    # "Input: Text, images" for both jev-1.14.0 and jev-1.13.0 ("It also reads
    # PNG and JPEG images anywhere in the request"); jev-latest and
    # jev-preview are aliases of jev-1.14.0. Upstream does not define
    # supports_vision for any of them, so each pair is in CAPABILITY_OVERRIDES.
    TYPESAFE_SYNTH_DATA: dict[str, dict[str, Any]] = {
        key: {"supports_vision": True}
        for key in ("typesafe/jev-1.14.0", "typesafe/jev-1.13.0", "typesafe/jev-latest", "typesafe/jev-preview")
    }

    # Decision 3.0 (d3-mini, d3-flash) — open-weight decision models from the
    # vLLM Semantic Router project, Apache-2.0: an input (text or JSON, plus
    # images and videos) and choice / yes-no / score questions in, a
    # probability for every answer out, no generated text. They are NOT
    # TypeSafe models and have no vendor API or price page: they are
    # self-hosted behind a System One endpoint, and listed under typesafe/
    # only because that is the provider a proxy routes /v1/systemone
    # upstreams through. The articulm- prefix keeps them apart from Jev.
    # A key names the product, not the build: the served weights may be a
    # fine-tuned or quantized derivative of the released ones.
    #
    # Prices are set by policy, not read from a vendor (there is none), with
    # Jev's tariff as the reference: input-only billing like every decision
    # model, d3-flash (8.39B) at Jev's $0.042 per M input tokens and d3-mini
    # (4.54B, about half the size) at half that. Revisit if the hosting cost
    # changes; nothing upstream will ever move these.
    #
    # max_input_tokens is 32,768, the longest input the model cards document
    # (a 32k-token text); the base models' 262,144 positions are not a
    # documented limit of the decision models.
    _ARTICULM_D3_COMMON: dict[str, Any] = {
        "litellm_provider": "typesafe",
        "mode": "evaluation",
        "max_input_tokens": 32768,
        "output_cost_per_token": 0.0,
        "supports_vision": True,
        "supports_video_input": True,
    }
    ARTICULM_D3_SYNTH_DATA: dict[str, dict[str, Any]] = {
        "typesafe/articulm-d3-mini": {
            **_ARTICULM_D3_COMMON,
            "source": "https://huggingface.co/vllm-sr/d3-mini",
            "input_cost_per_token": 2.1e-08,
        },
        "typesafe/articulm-d3-flash": {
            **_ARTICULM_D3_COMMON,
            "source": "https://huggingface.co/vllm-sr/d3-flash",
            "input_cost_per_token": 4.2e-08,
        },
    }
    TYPESAFE_SYNTH_DATA.update(ARTICULM_D3_SYNTH_DATA)

    # ── ArticuLM (self-hosted models) ─────────────────────────────────────
    # ArticuLM is the provider for models this catalogue's operators deploy
    # themselves. It is classified by HOST, not by brand, so it has no route
    # of its own: raw_data.litellm_provider carries the real route (the
    # gateway adapter that speaks the model's protocol), and the top-level
    # provider comes from the key prefix (PROVIDER_BY_KEY_PREFIX).
    #
    # Prices are the customer sale price, set by policy. Sources must be
    # public URLs; no hosting details belong in this public repo.
    PROVIDER_BY_KEY_PREFIX: dict[str, str] = {"articulm/": "articulm"}

    # Applied before PROVIDER_EXCLUSION_RULES: the route provider's reverse
    # whitelist (volcengine, typesafe) would otherwise drop these keys.
    ARTICULM_ALLOWED_KEYS = frozenset({
        "articulm/articulm-minimax-h3",
    })

    # Display names, one per ArticuLM key (the brand casing cannot be
    # derived from the key). A test requires an entry for every allowed key.
    ARTICULM_DISPLAY_NAMES: dict[str, str] = {
        "articulm/articulm-minimax-h3": "ArticuLM MiniMax H3",
    }

    # MiniMax H3 video. Billed on usage.completion_tokens at $1 per M tokens,
    # a policy sale price anchored to MiniMax's public rate for MiniMax-H3
    # (768P $0.08 per second, official pricing page): a 720p second costs the
    # same here. 480p is billed at the same per-token rate; MiniMax lists no
    # 480P tier for the standard model. Input video and images are not billed
    # separately. 2K is not offered. Capability flags wait for end-to-end
    # verification.
    ARTICULM_SYNTH_DATA: dict[str, dict[str, Any]] = {
        "articulm/articulm-minimax-h3": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "source": "https://platform.minimax.io/docs/guides/pricing",
            "output_cost_per_token": 1e-06,
        },
    }

    # Entries outside articulm/ that are also self-hosted with a policy price
    # (no vendor price page). Decision 3.0 stays under typesafe/ for now.
    SELF_HOSTED_KEYS = frozenset({
        "typesafe/articulm-d3-mini",
        "typesafe/articulm-d3-flash",
    })

    # Top-level `protocol`: the gateway route-prefix name, verbatim. New
    # values only by PR, checked against the gateway's provider list. Emitted
    # on host-classified (self-hosted) entries, where it equals
    # raw_data.litellm_provider; mirror gateways never emit it.
    PROTOCOLS = frozenset({"typesafe", "volcengine", "openai"})

    # zai/glm whitelist — only these keys are allowed through provider filter.
    # Includes models present on the LiteLLM source today, plus pre-staged SKUs
    # that exist on z.ai's official pricing page but are not yet synced upstream.
    # Pre-staged keys activate automatically once LiteLLM publishes them.
    ZAI_ALLOWED_KEYS = frozenset({
        # Pre-staged speech recognition and embeddings (see ZAI_SYNTH_DATA)
        "zai/glm-asr-2512",
        "zai/embedding-3",
        "zai/embedding-2",
        # Currently on LiteLLM source
        "zai/glm-5",
        "zai/glm-4.7",
        "zai/glm-4.6",
        "zai/glm-4.5",
        "zai/glm-4.5v",
        "zai/glm-4.5-x",
        "zai/glm-4.5-air",
        "zai/glm-4.5-airx",
        "zai/glm-4.5-flash",
        "zai/glm-4-32b-0414-128k",
        "zai/glm-5.1",
        "zai/glm-5.2",
        "zai/glm-5.3",
        "zai/glm-5.3-flash",
        # Pre-staged: on docs.z.ai but missing from LiteLLM source
        # (verified against the pinned snapshot, 2026-09-30)
        "zai/glm-5.4",  # ahead of release, see ZAI_SYNTH_DATA
        "zai/glm-5.3-flashx",
        "zai/glm-5.3-flashx-legal",
        "zai/glm-5-turbo",
        "zai/glm-4.7-flashx",
        "zai/glm-5v-turbo",
        "zai/glm-4.6v",
        "zai/glm-4.6v-flashx",
        "zai/glm-ocr",
    })

    # Segment-level casing overrides for GLM friendly-name formatting.
    # Shared between zai/ and bigmodel/ providers (both expose GLM family SKUs).
    # str.title() handles the common cases; this map only patches branded suffixes
    # that Title-Case would mangle (FlashX, AirX, OCR, etc.).
    ZAI_NAME_SEGMENT_OVERRIDES = {
        "flashx": "FlashX",
        "airx": "AirX",
        "ocr": "OCR",
        "asr": "ASR",  # GLM-ASR-2512
    }

    # Authoritative z.ai data overlay. Source: docs.z.ai (pricing, overview,
    # per-model guides, capability guides).
    #
    # Two roles:
    #   1. Pre-staged SKUs absent from upstream — complete records, and the
    #      only source for their capability flags.
    #   2. Overlays on upstream SKUs — ONLY fields upstream lacks or gets
    #      wrong. Capability flags here must be allowlisted in
    #      CAPABILITY_OVERRIDES (capability_check.py enforces it).
    #
    # ── How GLM capability flags are derived (2026-09-30) ─────────────────
    # z.ai documents capabilities per model GUIDE, and its overview table
    # maps each variant to its parent's guide — that mapping is the vendor's
    # own statement of family membership, so a variant inherits its parent
    # guide's capabilities:
    #     GLM-4.5-X / -Air / -AirX → glm-4.5      GLM-4.7-FlashX  → glm-4.7
    #     GLM-4.6V-FlashX          → glm-4.6v     GLM-5.3-FlashX  → glm-5.3-flash
    # Feature names map to LiteLLM flags as follows; nothing is set that the
    # vendor does not name:
    #     "Thinking" / "Deep Thinking"      → supports_reasoning
    #     "Function Call"                   → supports_function_calling, and
    #                                         supports_tool_choice (the
    #                                         function-calling guide documents
    #                                         `tool_choice`, "only supports
    #                                         `auto`")
    #     "Context Caching", or a published
    #     cached-input price                → supports_prompt_caching
    #     reasoning_effort levels           → supports_{max,low}_reasoning_effort
    #                                         ("only supported by GLM-5.2 and
    #                                         above"; values max / high, plus
    #                                         low on GLM-5.3 and 5.3-FLASH only)
    #
    # ⚠️ supports_response_schema is deliberately ABSENT on every GLM model.
    # z.ai's structured-output guide offers only {"type": "json_object"}; its
    # "Schema Validation" example validates client-side with the `jsonschema`
    # library. Setting the flag would make LiteLLM send a native json_schema
    # response_format z.ai does not implement, instead of falling back to
    # json_object. Upstream agrees (sets it on no zai/* key).
    #
    # GLM-5-Turbo and GLM-5V-Turbo are no longer on the z.ai overview or
    # pricing pages. They are kept by decision (2026-09-04) but NOT audited:
    # their existing flags are left as-is and no new ones are added, since
    # there is no current vendor page to derive them from.
    ZAI_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # ── Pre-staged SKUs (absent upstream) ─────────────────────────────
        "zai/glm-5.4": {
            # Pre-staged ahead of release, by request (2026-11-23): GLM-5.4
            # is not yet on docs.z.ai, docs.bigmodel.cn or upstream. Prices,
            # context and capability flags deliberately mirror zai/glm-5.3
            # ($1.4 in / $0.26 cached / $4.4 out per M, 1M context, 128K
            # output), except supports_vision, which is set by request.
            # Replace everything with z.ai's published data once it exists.
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
            "input_cost_per_token": 1.4e-06,
            "output_cost_per_token": 4.4e-06,
            "cache_read_input_token_cost": 2.6e-07,
            "supports_reasoning": True,
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
            "supports_max_reasoning_effort": True,
            "supports_low_reasoning_effort": True,
        },
        "zai/glm-5.3-flashx": {
            # Higher-throughput tier of GLM-5.3-Flash; overview maps it to the
            # glm-5.3-flash guide, which also documents 1M context and 128K
            # max output. List price per docs.z.ai pricing (2026-09-18):
            # $0.37 in / $0.075 cached / $1.25 out per M — three bare cells,
            # not the list+live pair z.ai uses for a discount.
            #
            # max_reasoning_effort: "GLM-5.2 and above" includes 5.3-FlashX.
            # low_reasoning_effort is NOT set — the thinking guide names only
            # "GLM-5.3 and GLM-5.3-FLASH" for `low`.
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
            "input_cost_per_token": 3.7e-07,
            "output_cost_per_token": 1.25e-06,
            "cache_read_input_token_cost": 7.5e-08,
            "supports_reasoning": True,
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
            "supports_max_reasoning_effort": True,
        },
        "zai/glm-5.3-flashx-legal": {
            # Legal-domain post-train of GLM-5.3-FlashX, listed in the
            # glm-5.3-flash guide's model codes (2026-11-06). Same price as
            # FlashX on docs.z.ai pricing: $0.37 in / $0.075 cached / $1.25
            # out per M; no access restriction or beta label there. The guide
            # gives no Legal-specific specs, so context and flags follow the
            # page-wide GLM-5.3-Flash family specs, as for FlashX (1M context,
            # 128K output, thinking always on, video / image / file input).
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
            "input_cost_per_token": 3.7e-07,
            "output_cost_per_token": 1.25e-06,
            "cache_read_input_token_cost": 7.5e-08,
            "supports_reasoning": True,
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
            "supports_max_reasoning_effort": True,
        },
        "zai/glm-5-turbo": {
            # Not audited — see the GLM-5-Turbo note above.
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
            "input_cost_per_token": 1.2e-06,
            "output_cost_per_token": 4.0e-06,
            "cache_read_input_token_cost": 0.24e-06,
            "supports_function_calling": True,
            "supports_vision": False,
        },
        "zai/glm-4.7-flashx": {
            # Inherits the glm-4.7 guide: Thinking, Function Call, Structured
            # Output (json_object only), Context Caching. Text-only.
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
            "input_cost_per_token": 0.07e-06,
            "output_cost_per_token": 0.4e-06,
            "cache_read_input_token_cost": 0.01e-06,
            "supports_reasoning": True,
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_prompt_caching": True,
            "supports_vision": False,
        },
        "zai/glm-5v-turbo": {
            # Not audited — see the GLM-5-Turbo note above.
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
            "input_cost_per_token": 1.2e-06,
            "output_cost_per_token": 4.0e-06,
            "cache_read_input_token_cost": 0.24e-06,
        },
        "zai/glm-4.6v": {
            # glm-4.6v guide: "native Function Calling"; overview: "Thinking
            # Mode Switch Support". Cached input is priced ($0.05).
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 128000,
            "max_output_tokens": 32000,
            "input_cost_per_token": 0.3e-06,
            "output_cost_per_token": 0.9e-06,
            "cache_read_input_token_cost": 0.05e-06,
            "supports_reasoning": True,
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
        },
        "zai/glm-4.6v-flashx": {
            # Inherits the glm-4.6v guide. Cached input is priced ($0.004).
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": 128000,
            "max_output_tokens": 32000,
            "input_cost_per_token": 0.04e-06,
            "output_cost_per_token": 0.4e-06,
            "cache_read_input_token_cost": 0.004e-06,
            "supports_reasoning": True,
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
        },
        "zai/glm-ocr": {
            # A layout-parsing tool (overview links /api-reference/tools/
            # layout-parsing), not a chat model: no thinking, tools or cache.
            "litellm_provider": "zai",
            "mode": "chat",
            "max_input_tokens": None,
            "max_output_tokens": None,
            "input_cost_per_token": 0.03e-06,
            "output_cost_per_token": 0.03e-06,
            "supports_function_calling": False,
            "supports_vision": True,
        },
        # ── Overlays on upstream SKUs ─────────────────────────────────────
        # Price/context fields upstream lacks or gets wrong, plus capability
        # overrides — every supports_* below is listed in CAPABILITY_OVERRIDES.
        #
        # Retired 2026-09-30, upstream now carrying them identically:
        # zai/glm-5.1, zai/glm-5.2 and zai/glm-5.3 pre-staged records (prices,
        # context, function calling). Their placeholder supports_vision=False
        # and supports_json_mode=False were dropped rather than allowlisted:
        # upstream leaves both undefined, and false/absent are equivalent to
        # every reader (downstream consumers act only on true).
        "zai/glm-5.3-flash": {
            # 1M context is one million, not 1024². docs.z.ai says "context
            # lengths of up to one million tokens"; upstream stores 1048576,
            # while its own glm-5.2 / glm-5.3 say 1000000. (v1.16.29)
            "max_input_tokens": 1000000,
            "supports_max_reasoning_effort": True,
            "supports_low_reasoning_effort": True,
        },
        "zai/glm-5.3": {
            "supports_max_reasoning_effort": True,
            "supports_low_reasoning_effort": True,
        },
        "zai/glm-5.2": {
            "supports_max_reasoning_effort": True,
        },
        "zai/glm-4.5v": {
            # z.ai overview lists 64K context; upstream says 128K.
            "max_input_tokens": 64000,
            "cache_read_input_token_cost": 0.11e-06,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
        },
        "zai/glm-4.5": {
            "cache_read_input_token_cost": 0.11e-06,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
        },
        "zai/glm-4.5-x": {
            "cache_read_input_token_cost": 0.45e-06,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
        },
        "zai/glm-4.5-air": {
            "cache_read_input_token_cost": 0.03e-06,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
        },
        "zai/glm-4.5-airx": {
            "cache_read_input_token_cost": 0.22e-06,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
        },
        # zai/glm-4-32b-0414-128k: no cached-input price on z.ai pricing ("-")
        # and not in the thinking guide's model list — nothing to add.
        #
        # ── Speech recognition ──────────────────────────────────────────
        # GLM-ASR-2512. docs.z.ai/guides/overview/pricing reads "$0.03 / MTok
        # (equivalent to approximately $0.0024/minute)"; the two halves
        # disagree by 100x. Measured usage (2026-10-26, api.z.ai and
        # open.bigmodel.cn alike): prompt_tokens ≈ 62 per request + 12.5 per
        # second, so ~$0.0024/minute is ~$3 / MTok, close to bigmodel.cn's
        # 16 CNY / MTok ($2.29). "$0.03" is read as a dropped digit and $3.00
        # stored — an inference, by decision (2026-10-26); confirm with z.ai.
        # Storing $0.03 would under-bill ~99%.
        #   • input_cost_per_token — billed when the response carries
        #     usage.prompt_tokens (sync: top-level usage; stream: the
        #     transcript.text.done event).
        #   • input_cost_per_second — z.ai's own $0.0024/minute, the
        #     fallback when no usage is reported, so a request is
        #     never billed $0. It omits the ~62-token fixed part per request.
        # Audio input only: wav / mp3, ≤ 25 MB, ≤ 30 s per request.
        "zai/glm-asr-2512": {
            "litellm_provider": "zai",
            "mode": "audio_transcription",
            "input_cost_per_token": 3e-06,
            "output_cost_per_token": 0.0,
            "input_cost_per_second": 4e-05,
            "source": "https://docs.z.ai/guides/overview/pricing",
            "supported_endpoints": ["/v1/audio/transcriptions"],
        },
        #
        # ── Text embeddings ─────────────────────────────────────────────
        # ⚠️ z.ai publishes neither an embeddings API nor a price: none on
        # docs.z.ai pricing, and docs.z.ai/llms.txt lists no Embeddings
        # endpoint (checked 2026-10-28). Added by decision (2026-10-28) at
        # bigmodel.cn's tariff so the two namespaces stay aligned: "0.5 元 /
        # 百万 Tokens", Batch API 0.25, at 7.0 CNY/USD. Whether api.z.ai
        # serves these models is unverified — no z.ai key was available.
        #   embedding-3: 256-2048 dimensions (default 2048), ≤ 3072 tokens per
        #     input string, ≤ 64 strings per request. embedding-2: 1024.
        # "8K" context gives no exact token count; max_input_tokens unset.
        "zai/embedding-3": {
            "litellm_provider": "zai",
            "mode": "embedding",
            "input_cost_per_token": 7.142857142857143e-08,
            "input_cost_per_token_batches": 3.5714285714285715e-08,
            "output_cost_per_token": 0.0,
            "output_vector_size": 2048,
            "source": "https://docs.bigmodel.cn/cn/guide/models/embedding/embedding-3",
            "supported_endpoints": ["/v1/embeddings"],
        },
        "zai/embedding-2": {
            "litellm_provider": "zai",
            "mode": "embedding",
            "input_cost_per_token": 7.142857142857143e-08,
            "input_cost_per_token_batches": 3.5714285714285715e-08,
            "output_cost_per_token": 0.0,
            "output_vector_size": 1024,
            "source": "https://docs.bigmodel.cn/cn/guide/models/embedding/embedding-2",
            "supported_endpoints": ["/v1/embeddings"],
        },
    }

    # ── Bigmodel (智谱开放平台 / bigmodel.cn) ──────────────────────────────
    # China-domestic counterpart to z.ai international. Same GLM models,
    # exposed under a distinct provider namespace so downstream consumers can
    # pick the endpoint they actually call.
    #
    # Pricing policy: bigmodel/* mirrors z.ai international (USD) verbatim.
    # bigmodel.cn's domestic RMB tariff is intentionally NOT reflected here.
    # See apply_bigmodel_synth for the mirroring mechanic.

    # Reverse-whitelist for bigmodel/glm-* SKUs. Only models with a sibling
    # zai/* entry providing input/output/cache prices are included.
    # Excluded (no public API price on bigmodel.cn's pricing page, checked
    # 2026-11-06): glm-4.6, glm-4.5, glm-4.5-x, glm-4.5-airx,
    # glm-4-32b-0414-128k. (bigmodel.cn's "GLM-4-AirX" is a different, older
    # 8K model, not glm-4.5-airx.) glm-4.5-flash / glm-4.6v-flash are
    # free-tier and filtered separately via the Zero Price rule.
    BIGMODEL_ALLOWED_KEYS = frozenset({
        "bigmodel/glm-5.4",
        "bigmodel/glm-5.2",
        "bigmodel/glm-5.3",
        "bigmodel/glm-5.3-flash",
        "bigmodel/glm-5.3-flashx",
        "bigmodel/glm-5.3-flashx-legal",
        "bigmodel/glm-5",
        "bigmodel/glm-4.7",
        "bigmodel/glm-4.5v",
        "bigmodel/glm-4.5-air",
        "bigmodel/glm-5.1",
        "bigmodel/glm-5-turbo",
        "bigmodel/glm-4.7-flashx",
        "bigmodel/glm-5v-turbo",
        "bigmodel/glm-4.6v",
        "bigmodel/glm-4.6v-flashx",
        "bigmodel/glm-asr-2512",
        "bigmodel/glm-ocr",
        "bigmodel/embedding-3",
        "bigmodel/embedding-2",
    })

    # Bigmodel SKU metadata. Neither prices nor capability flags are stored
    # here — both are derived from the sibling zai/<sku>, so the two
    # namespaces cannot disagree:
    #   • prices: apply_bigmodel_synth mirrors _BIGMODEL_MIRRORED_PRICE_FIELDS;
    #   • supports_*: CAPABILITY_MIRRORS maps every bigmodel/<sku> to
    #     zai/<sku>, applied by apply_capability_mirrors.
    # Each entry only carries the context window and the provider label.
    #
    # Source for context: docs.z.ai/guides/overview/overview (same models).
    #
    # Every bigmodel/* SKU is pre-staged (LiteLLM upstream does not carry
    # bigmodel/* keys), so apply_bigmodel_synth injects them wholesale.
    BIGMODEL_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # Text models
        "bigmodel/glm-5.4": {
            # Pre-staged with zai/glm-5.4 (2026-11-23); prices and flags are
            # mirrored from it, so only the context window lives here.
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-5.2": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-5.3": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-5.3-flashx": {
            # Domestic bigmodel quotes CNY (2 / 7 / 0.57 元 per M), but this
            # catalogue mirrors the z.ai USD book for bigmodel/*, as it has
            # since v1.9.0.
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-5.3-flashx-legal": {
            # bigmodel.cn lists it at 2 / 7 / 0.57 CNY per M, the same as
            # FlashX; prices mirror zai/ as for every bigmodel SKU.
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-5.3-flash": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-5": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-4.7": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-4.5-air": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 128000,
            "max_output_tokens": 32000,
        },
        "bigmodel/glm-5.1": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-5-turbo": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-4.7-flashx": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
        },
        # Vision models
        "bigmodel/glm-5v-turbo": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 200000,
            "max_output_tokens": 128000,
        },
        "bigmodel/glm-4.6v": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 128000,
            "max_output_tokens": 32000,
        },
        "bigmodel/glm-4.6v-flashx": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 128000,
            "max_output_tokens": 32000,
        },
        "bigmodel/glm-4.5v": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
            "max_input_tokens": 64000,
            "max_output_tokens": 32000,
        },
        # ── Speech recognition ──────────────────────────────────────────
        # GLM-ASR-2512. Prices (input_cost_per_token, output_cost_per_token,
        # input_cost_per_second) are mirrored from zai/glm-asr-2512 like
        # every other bigmodel SKU, by decision (2026-10-26). bigmodel.cn's
        # own tariff is 16 CNY / MTok (≈ $2.29), below the mirrored $3.00.
        "bigmodel/glm-asr-2512": {
            "litellm_provider": "bigmodel",
            "mode": "audio_transcription",
            "source": "https://docs.bigmodel.cn/cn/guide/start/pricing",
            "supported_endpoints": ["/v1/audio/transcriptions"],
        },
        # ── Layout parsing ─────────────────────────────────────────────
        # GLM-OCR. bigmodel.cn now lists a public API price (0.2 / 0.2 CNY
        # per M, no cache, "32K" context; checked 2026-11-06), which is what
        # kept it out before. Prices mirror zai/glm-ocr ($0.03 / $0.03). The
        # context is left unset like the zai record: "32K" is not an exact
        # token count.
        "bigmodel/glm-ocr": {
            "litellm_provider": "bigmodel",
            "mode": "chat",
        },
        # ── Text embeddings ─────────────────────────────────────────────
        # Prices (input / batch / output) are mirrored from zai/embedding-*,
        # like every other bigmodel SKU. They equal bigmodel.cn's own tariff
        # (0.5 CNY / M, Batch 0.25), which is where the zai records got them.
        "bigmodel/embedding-3": {
            "litellm_provider": "bigmodel",
            "mode": "embedding",
            "output_vector_size": 2048,
            "source": "https://docs.bigmodel.cn/cn/guide/models/embedding/embedding-3",
            "supported_endpoints": ["/v1/embeddings"],
        },
        "bigmodel/embedding-2": {
            "litellm_provider": "bigmodel",
            "mode": "embedding",
            "output_vector_size": 1024,
            "source": "https://docs.bigmodel.cn/cn/guide/models/embedding/embedding-2",
            "supported_endpoints": ["/v1/embeddings"],
        },
    }


    # Price fields mirrored from zai/<sku> onto bigmodel/<sku>.
    # Only these propagate; everything else is bigmodel-owned metadata.
    _BIGMODEL_MIRRORED_PRICE_FIELDS = (
        "input_cost_per_token",
        "output_cost_per_token",
        "cache_read_input_token_cost",
        "input_cost_per_second",  # glm-asr-2512's no-usage fallback
        "input_cost_per_token_batches",  # embedding-3 / -2 Batch API price
    )

    # ── DeepSeek (api.deepseek.com) ───────────────────────────────────────
    # Reverse-whitelist for deepseek/* SKUs. The official pricing page
    # (api-docs.deepseek.com/quick_start/pricing, snapshot 2026-09-16) lists
    # exactly TWO models, and these are they:
    #
    #   deepseek-flash    DeepSeek-V4.1-Flash   $0.30 / $1.20, cache $0.006
    #                     1M ctx, 384K out, VISION, FIM (non-thinking only)
    #   deepseek-v4-pro   DeepSeek-V4-Pro-0813  $1.32 / $3.96, cache $0.044
    #                     1M ctx, 384K out, no vision
    #   (peak rates; off-peak is exactly half — see the note below)
    #
    # deepseek-v4-flash is carried as a THIRD key: a legacy alias, not a
    # third model. DeepSeek consolidated the Flash line into V4.1-Flash
    # (vision built in) and renamed the SKU to plain "deepseek-flash", with
    # this footnote:
    #
    #   "The legacy names deepseek-v4-flash and deepseek-v4-flash-vision-exp
    #    are still accepted, but the corresponding models have been retired,
    #    their requests are served by the DeepSeek-V4.1-Flash model and
    #    billed at the Flash price."
    #
    # So unlike the shut-down OpenAI/Gemini keys retired in v1.16.31/32, the
    # legacy names still RESOLVE. deepseek-v4-flash is kept so callers that
    # already reference it keep working; upstream carries it byte-identical
    # to deepseek-flash (verified 2026-09-16), so it picks up the V4.1 price
    # automatically and cannot drift from the canonical entry.
    #
    # ⚠️ Its friendly name renders "DeepSeek-V4-Flash", but the model behind
    # it is V4.1-Flash. The name comes from the key, and the key is the
    # legacy one. Prefer deepseek-flash for anything new.
    #
    # deepseek-v4-flash-vision-exp stays OUT (retired v1.16.33): it names an
    # experimental vision variant that no longer exists as a distinct model,
    # and V4.1-Flash has vision natively, so the key is actively misleading
    # rather than merely redundant.
    #
    # Excluded for being deprecated / no longer listed officially:
    #   - deepseek-chat, deepseek-reasoner: scheduled deprecation 2026-07-24
    #   - deepseek-v3, deepseek-v3.2, deepseek-r1, deepseek-coder:
    #     superseded by V4, not on official pricing page
    DEEPSEEK_ALLOWED_KEYS = frozenset({
        "deepseek/deepseek-flash",
        "deepseek/deepseek-v4-flash",
        "deepseek/deepseek-v4.1-flash",
        "deepseek/deepseek-v4-pro",
    })

    # DeepSeek alias mirrors: <alias key> -> <canonical source key>.
    #
    # ⚠️ deepseek-v4.1-flash IS NOT A DEEPSEEK API NAME. On
    # api-docs.deepseek.com "DeepSeek-V4.1-Flash" appears only in the MODEL
    # VERSION row; the callable names are exactly deepseek-flash,
    # deepseek-v4-flash, deepseek-v4-flash-vision-exp and deepseek-v4-pro.
    # Upstream carries no deepseek/deepseek-v4.1-flash either — only
    # third-party rehosts use the v4.1 spelling
    # (openrouter/deepseek/deepseek-v4.1-flash,
    # fireworks_ai/.../deepseek-v4p1-flash).
    #
    # It is carried as a PROJECT alias by request, for proxies that expose
    # the version-style name to their own callers. A request sent straight
    # to api.deepseek.com under this name is expected to fail; route it to
    # deepseek-flash.
    #
    # MIRRORED, NOT HAND-WRITTEN. Copying the canonical entry at build time
    # is what keeps the alias from drifting. Six overlays in this file have
    # rotted from a hand-copied price (v1.16.18 / 20 / 23 / 24 / 29 / 30),
    # and an alias whose price is a literal is that same failure waiting to
    # happen. Same mechanic as NEWAPI_MIRROR_SOURCES, minus the
    # litellm_provider rewrite since the namespace is unchanged.
    DEEPSEEK_ALIAS_SOURCES: dict[str, str] = {
        "deepseek/deepseek-v4.1-flash": "deepseek/deepseek-flash",
    }

    # Moonshot (Kimi) whitelist — reverse-whitelist for moonshot/* keys.
    # Scope is exactly the "Multi-modal Model" table of platform.kimi.ai's
    # official Model List (snapshot 2026-09-04): the four SKUs below and
    # nothing else. Upstream still carries the whole deprecated back
    # catalogue (kimi-k2.5, the moonshot-v1 family, kimi-latest, the kimi-k2
    # previews — all retired by 2026-08-31 and now returning 404), which is
    # what the whitelist keeps out.
    #
    # kimi-k3 / kimi-k2.7-code / kimi-k2.7-code-highspeed are pre-staged and
    # injected via MOONSHOT_SYNTH_DATA (absent upstream). kimi-k2.6 is NOT —
    # upstream carries it complete and correct, so it is whitelisted only.
    MOONSHOT_ALLOWED_KEYS = frozenset({
        "moonshot/kimi-k3",
        "moonshot/kimi-k3.1-pro",
        "moonshot/kimi-k3.1-pro-highspeed",
        "moonshot/kimi-k2.7-code",
        "moonshot/kimi-k2.7-code-highspeed",
        "moonshot/kimi-k2.6",
    })

    # Moonshot / Kimi. kimi-k3 and kimi-k2.7-code were pre-staged and are now
    # carried upstream, so their entries hold only what upstream lacks;
    # kimi-k2.7-code-highspeed is still absent upstream and stays a complete
    # record. Prices from platform.kimi.ai/docs/pricing. The K2.7 Code prices
    # moved into the /docs/pricing/chat table; the former chat-k2.7-code page
    # now redirects away from pricing (checked 2026-11-24).
    #
    # Retired 2026-09-30, upstream now carrying them identically: prices,
    # context and the core capability flags of kimi-k3 / kimi-k2.7-code. Also
    # dropped: supports_system_messages / _native_streaming /
    # _parallel_function_calling. Upstream never set them, they are not in
    # the catalogue's minimum flag set, and LiteLLM reads them only in the
    # OpenAI o-series / Azure / Vertex transformations — never for moonshot —
    # so they were forwarded with no effect.
    #
    # K3-series cache WRITES are billed per TTL ("5m writes" / "1h writes"
    # columns, platform.kimi.ai/docs/pricing/chat). They are stored as
    # cache_creation_input_token_cost (5m) and ..._above_1hr (1h), the fields
    # LiteLLM's calculate_cache_writing_cost reads. Upstream carries neither.
    # Caveat: on Chat Completions Kimi reports writes in
    # usage.prompt_tokens_details.cache_write_tokens (docs/guide/
    # context-caching), which LiteLLM's usage parsing may not read, in which
    # case writes are billed as ordinary input. That happens to be exact for
    # 5m writes (the 5m price equals the input price on every K3 model) and
    # half the price for 1h writes. The fields are right either way.
    MOONSHOT_SYNTH_DATA: dict[str, dict[str, Any]] = {
        "moonshot/kimi-k3": {
            "input_cost_per_token_cache_hit": 3e-07,
            "supported_endpoints": ["/v1/chat/completions"],
            # CAPABILITY_OVERRIDES: `max` is K3's documented DEFAULT effort.
            "supports_max_reasoning_effort": True,
            "cache_creation_input_token_cost": 3e-06,  # 5m writes $3.00
            "cache_creation_input_token_cost_above_1hr": 6e-06,  # 1h writes $6.00
            # Batch API: 60% of standard, per platform.kimi.ai/docs/pricing/batch
            # (2026-11-03). The 1h batch write has no upstream field name, so it
            # is not stored; batch 1h writes fall back to the standard 1h rate.
            "input_cost_per_token_batches": 1.8e-06,
            "output_cost_per_token_batches": 9e-06,
            "cache_read_input_token_cost_batches": 1.8e-07,
            "cache_creation_input_token_cost_batches": 1.8e-06,
        },
        # Kimi K3.1 Pro — "a post-trained version of Kimi K3", 1M context
        # (docs/guide/kimi-k3-1-pro-quickstart, seen 2026-10-26). Upstream has
        # carried it since the fcef9cd pin with the same prices and context, so
        # the record below only re-asserts them; of its supports_* flags, only
        # the three upstream lacks remain. $2.00 in / $10.00 out, cached $0.20,
        # writes $2.00 (5m) / $4.00 (1h). The quickstart documents: thinking
        # always on, reasoning_effort low / high / max (default max), image and
        # video input, json_schema structured output, tool_choice, automatic
        # TTL caching; max_completion_tokens defaults to 131072 and "can be
        # set up to 1048576". Web search is "not recommended for production"
        # and is not flagged.
        "moonshot/kimi-k3.1-pro": {
            "litellm_provider": "moonshot",
            "mode": "chat",
            "input_cost_per_token": 2e-06,
            "output_cost_per_token": 1e-05,
            "cache_read_input_token_cost": 2e-07,
            "input_cost_per_token_cache_hit": 2e-07,
            "cache_creation_input_token_cost": 2e-06,
            "cache_creation_input_token_cost_above_1hr": 4e-06,
            # Batch API: 60% of standard, per platform.kimi.ai/docs/pricing/batch
            # (2026-11-03). The 1h batch write has no upstream field name, so it
            # is not stored; batch 1h writes fall back to the standard 1h rate.
            "input_cost_per_token_batches": 1.2e-06,
            "output_cost_per_token_batches": 6e-06,
            "cache_read_input_token_cost_batches": 1.2e-07,
            "cache_creation_input_token_cost_batches": 1.2e-06,
            "max_input_tokens": 1048576,
            "max_output_tokens": 1048576,
            "max_tokens": 1048576,
            "reasoning_effort_levels": ["low", "high", "max"],
            "source": "https://platform.kimi.ai/docs/pricing/chat",
            "supported_endpoints": ["/v1/chat/completions"],
            # CAPABILITY_OVERRIDES: upstream leaves these three undefined.
            "supports_tool_choice": True,
            "supports_max_reasoning_effort": True,
            "supports_video_input": True,
        },
        # Kimi K3.1 Pro Highspeed — "2-3x the speed of K3.1 Pro". $4.00 in /
        # $20.00 out, writes $4.00 / $8.00, but cached input stays $0.20, the
        # same as K3.1 Pro (not double). Flags come from CAPABILITY_MIRRORS.
        "moonshot/kimi-k3.1-pro-highspeed": {
            "litellm_provider": "moonshot",
            "mode": "chat",
            "input_cost_per_token": 4e-06,
            "output_cost_per_token": 2e-05,
            "cache_read_input_token_cost": 2e-07,
            "input_cost_per_token_cache_hit": 2e-07,
            "cache_creation_input_token_cost": 4e-06,
            "cache_creation_input_token_cost_above_1hr": 8e-06,
            "max_input_tokens": 1048576,
            "max_output_tokens": 1048576,
            "max_tokens": 1048576,
            "reasoning_effort_levels": ["low", "high", "max"],
            "source": "https://platform.kimi.ai/docs/pricing/chat",
            "supported_endpoints": ["/v1/chat/completions"],
        },
        "moonshot/kimi-k2.7-code": {
            "input_cost_per_token_cache_hit": 1.9e-07,
            "source": "https://platform.kimi.ai/docs/pricing/chat",
            "supported_endpoints": ["/v1/chat/completions"],
            # Batch API (platform.kimi.ai/docs/pricing/batch, 2026-11-03).
            # K2 models take no cache writes.
            "input_cost_per_token_batches": 5.7e-07,
            "output_cost_per_token_batches": 2.4e-06,
            "cache_read_input_token_cost_batches": 1.14e-07,
        },
        # Batch API only. The batch table lists cached input at $0.10, not
        # 60% of the standard $0.16 ($0.096); the published figure is stored.
        "moonshot/kimi-k2.6": {
            "input_cost_per_token_batches": 5.7e-07,
            "output_cost_per_token_batches": 2.4e-06,
            "cache_read_input_token_cost_batches": 1e-07,
        },
        # Kimi K2.7 Code HighSpeed — "the same model as Kimi K2.7 Code, but
        # with an output speed of approximately 180 Tokens/s" (vendor). $1.90
        # in / $8.00 out per M, cache-hit $0.38; 256K context. Capability flags
        # are NOT written here: CAPABILITY_MIRRORS copies them from
        # kimi-k2.7-code, so "same model" stays true by construction.
        "moonshot/kimi-k2.7-code-highspeed": {
            "litellm_provider": "moonshot",
            "mode": "chat",
            "input_cost_per_token": 1.9e-06,
            "output_cost_per_token": 8e-06,
            "cache_read_input_token_cost": 3.8e-07,
            "input_cost_per_token_cache_hit": 3.8e-07,
            "max_input_tokens": 262144,
            "max_output_tokens": 262144,
            "max_tokens": 262144,
            "source": "https://platform.kimi.ai/docs/pricing/chat",
            "supported_endpoints": ["/v1/chat/completions"],
        },
    }

    # ── DashScope (Alibaba Cloud Model Studio / 阿里云百炼) ───────────────
    # "DashScope" is the API/SDK name (dashscope.aliyuncs.com,
    # DASHSCOPE_API_KEY); "Model Studio" / 百炼 is the product brand for the
    # same service. LiteLLM upstream names the provider after the technical
    # identifier — verified 2026-08-29: 45 upstream keys carry
    # litellm_provider "dashscope" and the "dashscope/" prefix, and there is
    # no competing bailian / alibaba / aliyun / modelscope label. Using the
    # same namespace means an upstream key of the same name merges cleanly
    # instead of colliding with an invented one.
    #
    # NOT related to ModelScope (魔搭): that is Alibaba's open-weights
    # community hub, a different product with no upstream provider label.
    DASHSCOPE_ALLOWED_KEYS = frozenset({
        # Qwen 4 generation: the flagship, single-tier (0 < tokens <= 1M) on
        # the International tariff, so it fits the flat schema like
        # qwen3.8-max. See DASHSCOPE_SYNTH_DATA.
        "dashscope/qwen4-max",
        # Open-source sparse MoE build of Qwen 4 (35B total, ~3B active),
        # single-tier; admitted by decision on 2026-12-05. See
        # DASHSCOPE_SYNTH_DATA.
        "dashscope/qwen4-35b-a3b",
        # Qwen 3.8 generation. All three are single-tier on the official
        # tariff (no 阶梯计价 / input-size bands), which is what lets them fit
        # the flat input/output/cache_read schema this catalogue uses. The
        # 3.7 and older generations are mostly tiered and stay out until
        # tiered pricing is modelled — see the README for the gap.
        "dashscope/qwen3.8-flash",
        "dashscope/qwen3.8-max",
        "dashscope/qwen3.8-2.4t-a95b",
        # Open-source dense 27B vision-language build, single-tier; admitted by
        # decision on 2026-11-14. See DASHSCOPE_SYNTH_DATA.
        "dashscope/qwen3.8-27b",
        # Omni (text / image / audio / video in, text out), single-tier:
        # $0.15 in / $0.47 out / $0.016 implicit cache, one rate for every
        # input modality (qwencloud.com/pricing/api, 2026-11-06). Upstream
        # carries it at exactly those prices; admitted by decision on
        # 2026-11-06, widening the scope beyond flagship text models.
        "dashscope/qwen3.8-omni-flash",
        # Alibaba's decision model (type "decision", like gemini-decision-1
        # and TypeSafe Jev), input-only price; admitted by decision on
        # 2026-12-08. See DASHSCOPE_SYNTH_DATA.
        "dashscope/decision-model",
        # Qwen 3.7 generation. qwen3.7-plus and qwen3.7-flash are TIERED by
        # request input size; see the tiered_pricing note in
        # DASHSCOPE_SYNTH_DATA for how that is represented.
        "dashscope/qwen3.7-max",
        "dashscope/qwen3.7-plus",
        "dashscope/qwen3.7-flash",
    })

    # DashScope overlays. Upstream now carries qwen3.8-flash, qwen3.8-max,
    # qwen3.7-max and qwen3.7-plus; qwen3.8-2.4t-a95b and qwen3.7-flash are
    # still absent and stay complete pre-staged records.
    #
    # Currency: USD-native. Alibaba publishes two separate tariffs — domestic
    # 百炼 in CNY and International in USD. Upstream's dashscope prices are
    # the International USD figures (dashscope/qwen3.8-max is $2 / $6 while
    # 百炼 lists 12 / 36 CNY, which is NOT 12/7), so store USD directly. Do
    # NOT route these through _cny_per_m_to_usd_per_token.
    #
    # Capability flags follow Alibaba's own per-feature model lists:
    #   supports_response_schema — the structured-output guide's JSON Schema
    #     tab (2026-09-30): "Qwen3.7-Plus series, Qwen3.7-Flash series,
    #     Qwen3.7-Max series, Qwen3.8-Max series, and Qwen3.8-Flash series
    #     models." The open-source Qwen3.8 build (qwen3.8-2.4t-a95b) appears
    #     only on the JSON Object tab, so it does NOT get the flag.
    #   supports_vision — help.aliyun.com/zh/model-studio/vision image-count
    #     tiers: Qwen3.8-Max, Qwen3.8-Flash, Qwen3.7-Plus at 2,048 images;
    #     Qwen3.7-Flash and older at 256. qwen3.7-max is in neither tier.
    #
    # Retired 2026-09-30: dashscope/qwen3.8-flash. Pre-staged on 2026-08-29;
    # upstream now carries it with every price, context and capability field
    # identical. Two lessons from that entry, kept because they still apply:
    #   • Read cache prices off the published table; never derive them from a
    #     ratio. The ratio varies per model AND per currency (qwen3.8-flash
    #     $0.016 against $0.15 = 10.7%; qwen3.8-max $0.25 against $2 = 12.5%;
    #     the CNY book differs again). The flag is wrong three times over if
    #     you use the Context Cache doc's "typically 10% / 20%" rule of thumb.
    #   • Do not infer capabilities from absence on the "选择模型 / Recommended
    #     models" page: each category there is a curated shortlist ending in
    #     查看更多. qwen3.8-flash IS multimodal (model card: "Text & Code |
    #     Image | Video"; vision docs: top 2,048-image tier).
    DASHSCOPE_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # Qwen4-Max — the Qwen 4 flagship, GA ("qwen4-max (Latest Model)";
        # qwen4-max-preview is a separate Token-Plan-only model). qwencloud
        # API pricing, International (2026-11-17): $1.5 in / $4.5 out /
        # $0.075 implicit cache per M, single tier; the model page shows the
        # same $1.5 / $4.5 for 0 < tokens <= 1M. Limits are the non-thinking
        # ones (991,808 in / 131,072 out). Upstream main carries the key with
        # the same price but no cache-read rate; the pinned snapshot lacks
        # it, so the full record is injected here. On the pin bump that
        # brings it in, keep only cache_read_input_token_cost (and source).
        # Explicit-cache prices are not modelled, as for its siblings.
        "dashscope/qwen4-max": {
            "litellm_provider": "dashscope",
            "mode": "chat",
            "max_input_tokens": 991808,
            "max_output_tokens": 131072,
            "max_tokens": 131072,
            "source": "https://www.qwencloud.com/pricing/api",
            "input_cost_per_token": _usd_per_m_to_usd_per_token(1.5),
            "output_cost_per_token": _usd_per_m_to_usd_per_token(4.5),
            "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.075),
            "supports_function_calling": True,
            "supports_parallel_function_calling": True,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
            "supports_response_schema": True,
            "supports_vision": True,
            "supports_video_input": True,
            "supports_web_search": True,
        },
        # Qwen4-35B-A3B — "the open-source version from the latest flagship
        # series" (qwencloud.com/models/qwen4-35b-a3b, 2026-12-05): sparse MoE,
        # 35B total / ~3B active; input Text / Image / Video, output Text;
        # $0.06 in / $0.36 out / $0.003 implicit cache per M, one flat rate;
        # max input 991K, max output 128K (non-thinking), 1M context. The
        # Model Studio International price table shows the same $0.06 / $0.36
        # single tier (0 < tokens <= 1M). Not on LiteLLM upstream, so
        # injected. Explicit-cache prices ($0.075 5-minute creation / $0.003
        # read) are not modelled, as for its siblings.
        "dashscope/qwen4-35b-a3b": {
            "litellm_provider": "dashscope",
            "mode": "chat",
            "max_input_tokens": 991808,
            "max_output_tokens": 131072,
            "max_tokens": 131072,
            "source": "https://www.qwencloud.com/models/qwen4-35b-a3b",
            "input_cost_per_token": _usd_per_m_to_usd_per_token(0.06),
            "output_cost_per_token": _usd_per_m_to_usd_per_token(0.36),
            "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.003),
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
            "supports_video_input": True,
        },
        # Qwen3.8-2.4T-A95B — per its qwencloud.com/models card, "the
        # open-source release of Qwen's latest flagship", 2.4T total
        # parameters with ~95B activated. Same tariff as qwen3.8-max
        # ($2 / $6 / $0.25 per M) and the same published spec chips
        # ("1 M Context", "131.1 K Max Out"). Not on LiteLLM upstream, so
        # injected.
        #
        # supports_vision: the card does not carry an explicit modality tag
        # row, but it is the open-source build of the same flagship as
        # qwen3.8-max (tagged "Text & Code | Image | Video") and its own
        # benchmark list is multimodal — BabyVision 82.0, OSWorld 86.1.
        # Weaker evidence than flash/max; revisit if Alibaba publishes a
        # modality table for it.
        "dashscope/qwen3.8-2.4t-a95b": {
            "litellm_provider": "dashscope",
            "mode": "chat",
            "max_input_tokens": 991808,
            "max_output_tokens": 131072,
            "max_tokens": 131072,
            "source": "https://www.qwencloud.com/pricing/api",
            "input_cost_per_token": _usd_per_m_to_usd_per_token(2.0),
            "output_cost_per_token": _usd_per_m_to_usd_per_token(6.0),
            "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.25),
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
        },
        # Qwen3.8-27B — "native vision-language dense model" (qwencloud.com/
        # models/qwen3.8-27b, 2026-11-14): input Text / Image / Video, output
        # Text; $0.5 in / $3 out / $0.1 implicit cache per M; max input 991K,
        # max output 131K, 1M context. The Model Studio International price
        # table shows the same $0.5 / $3 single tier (0 < tokens <= 1M). The
        # qwencloud API pricing table does not list it yet. Not on LiteLLM
        # upstream under dashscope/, so injected. Explicit-cache prices
        # ($0.625 creation / $0.05 read) are not modelled, as for its siblings.
        # Decision Model — "a structured decision model for high-frequency
        # business decisions" (qwencloud.com/models/decision-model,
        # 2026-12-08): typed questions (choice, yes/no, score) over text and
        # images, answered with probability distributions and confidence
        # scores. Input $0.042 per M, no output price (max output "—"), the
        # same in every region on the Model Studio model page; Cache, Batches,
        # Function Calling and Structured Output are all "Unsupported".
        # Context and max input 268,288. Called with a System One-style
        # "state" body on the compatible-mode /systemone route, so
        # GATEWAY_ENDPOINTS adds /v1/decisions as for the other decision
        # models. mode "evaluation" (type "decision"), as for
        # gemini-decision-1 and TypeSafe Jev. Not on LiteLLM upstream, so
        # injected.
        "dashscope/decision-model": {
            "litellm_provider": "dashscope",
            "mode": "evaluation",
            "max_input_tokens": 268288,
            "source": "https://www.qwencloud.com/models/decision-model",
            "supported_endpoints": ["/v1/systemone"],
            "input_cost_per_token": _usd_per_m_to_usd_per_token(0.042),
            "output_cost_per_token": 0.0,
            "supports_vision": True,
        },
        "dashscope/qwen3.8-27b": {
            "litellm_provider": "dashscope",
            "mode": "chat",
            "max_input_tokens": 991808,
            "max_output_tokens": 131072,
            "max_tokens": 131072,
            "source": "https://www.qwencloud.com/models/qwen3.8-27b",
            "input_cost_per_token": _usd_per_m_to_usd_per_token(0.5),
            "output_cost_per_token": _usd_per_m_to_usd_per_token(3.0),
            "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.1),
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
            "supports_vision": True,
            "supports_video_input": True,
        },
        # ── Qwen 3.7 ─────────────────────────────────────────────────────
        # PRICES ARE THE EFFECTIVE (DISCOUNTED) ONES, per request: store what
        # callers are actually billed today. qwencloud shows the promotions
        # as strikethrough list + live price, with no published end date —
        # so unlike the GLM-5.3-Flash overlay (which carries a 2026-09-09
        # deadline) there is no date to schedule a revert against. Each entry
        # therefore records its list price inline so restoring it is a
        # copy-paste once the promotion lapses.
        #
        # HOW TO TELL A PROMOTION HAS LAPSED. qwencloud's price cells are
        # machine-readable: a discounted cell renders three spans —
        # `originalPrice`, `discountedPrice`, `discountTag` ("20% off") —
        # while an undiscounted cell is a bare price string. Check the cell
        # markup, not the rendered number; a promotion ending looks exactly
        # like a price rise if you only read the text. qwen3.7-max lapsed
        # this way on 2026-09-04 (see the retirement note below).
        #
        # TIERED PRICING. qwen3.7-plus and qwen3.7-flash bill at a unit price
        # that depends on the request's total input size (阶梯计价). Both the
        # full ladder and flat fields are written:
        #   * tiered_pricing — the whole ladder, matching the upstream shape
        #     (range + per-tier costs), extended with a per-tier
        #     cache_read_input_token_cost since qwencloud publishes one.
        #     Tier-aware consumers should read this.
        #   * input/output/cache_read_cost — set to the HIGHEST tier. A
        #     consumer that ignores the ladder then over-bills (visible, and
        #     the customer complains) instead of under-billing (silent
        #     revenue loss). Same never-under-bill rule used for the DeepSeek
        #     peak tariff and the BytePlus list price.
        # dashscope/qwen3.7-max ENTRY RETIRED 2026-09-04.
        #
        # It existed for one reason: to overlay the 50%-off effective price
        # ($1.25 / $3.75 / $0.25) onto upstream, which carried the list price.
        # The promotion has ended — verified in the DOM, not by eyeballing the
        # number: the qwen3.7-max row is now three bare price cells with no
        # `discountTag`, while qwen3.7-plus in the same table still renders the
        # full originalPrice/discountedPrice/discountTag triple. Effective now
        # equals list ($2.5 / $7.5 / $0.5), which is exactly what upstream has,
        # so keeping the entry would under-bill by 50% on every token.
        #
        # Nothing else in the entry was load-bearing: upstream already carries
        # max_input_tokens 991808, max_output_tokens 65536, function_calling,
        # tool_choice, reasoning and prompt_caching identically. The two
        # negative flags were no-ops — upstream leaves supports_vision unset,
        # and supports_json_output reads supports_json_mode with a False
        # default. qwen3.7-max is still text-only: it appears in NEITHER
        # image-count tier of help.aliyun.com/zh/model-studio/vision (which
        # lists 3.8-Max / 3.8-Flash / 3.7-Plus at 2,048 images, and 3.7-Flash
        # and older at 256).
        "dashscope/qwen3.7-plus": {
            # Two tiers, currently 20% off. List: <=256K $0.4 / $1.6 / $0.08;
            # 256K-1M $1.2 / $4.8 / $0.24.
            "source": "https://www.qwencloud.com/pricing/api",
            "tiered_pricing": [
                {
                    "range": [0, 256000.0],
                    "input_cost_per_token": _usd_per_m_to_usd_per_token(0.32),
                    "output_cost_per_token": _usd_per_m_to_usd_per_token(1.28),
                    "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.064),
                },
                {
                    "range": [256000.0, 1000000.0],
                    "input_cost_per_token": _usd_per_m_to_usd_per_token(0.96),
                    "output_cost_per_token": _usd_per_m_to_usd_per_token(3.84),
                    "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.192),
                },
            ],
            # Flat fields = highest tier (256K-1M).
            "input_cost_per_token": _usd_per_m_to_usd_per_token(0.96),
            "output_cost_per_token": _usd_per_m_to_usd_per_token(3.84),
            "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.192),
            # supports_vision comes from upstream (top 2,048-image tier per
            # the vision docs); nothing to override.
        },
        "dashscope/qwen3.7-flash": {
            # Three tiers, no promotion — these are list prices.
            # Not on LiteLLM upstream at all.
            "litellm_provider": "dashscope",
            "mode": "chat",
            "max_input_tokens": 991808,
            # max_output_tokens INFERRED from the 3.7 siblings upstream
            # (qwen3.7-max / qwen3.7-plus both 65,536); qwencloud publishes
            # spec chips only for the 3.8 cards. Correct if Alibaba states
            # a different figure.
            "max_output_tokens": 65536,
            "max_tokens": 65536,
            "source": "https://www.qwencloud.com/pricing/api",
            "tiered_pricing": [
                {
                    "range": [0, 32000.0],
                    "input_cost_per_token": _usd_per_m_to_usd_per_token(0.03),
                    "output_cost_per_token": _usd_per_m_to_usd_per_token(0.13),
                    "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.006),
                },
                {
                    "range": [32000.0, 256000.0],
                    "input_cost_per_token": _usd_per_m_to_usd_per_token(0.1),
                    "output_cost_per_token": _usd_per_m_to_usd_per_token(0.4),
                    "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.02),
                },
                {
                    "range": [256000.0, 1000000.0],
                    "input_cost_per_token": _usd_per_m_to_usd_per_token(0.2),
                    "output_cost_per_token": _usd_per_m_to_usd_per_token(0.8),
                    "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.04),
                },
            ],
            # Flat fields = highest tier (256K-1M).
            "input_cost_per_token": _usd_per_m_to_usd_per_token(0.2),
            "output_cost_per_token": _usd_per_m_to_usd_per_token(0.8),
            "cache_read_input_token_cost": _usd_per_m_to_usd_per_token(0.04),
            "supports_function_calling": True,
            "supports_tool_choice": True,
            "supports_reasoning": True,
            "supports_prompt_caching": True,
            "supports_response_schema": True,
            # 256-image tier per the vision docs.
            "supports_vision": True,
        },
        # NOTE: dashscope/qwen3.8-max is deliberately absent from this dict.
        # Upstream already carries it, and its prices were checked field by
        # field against qwencloud.com/pricing/api on 2026-08-29 ($2 / $6 /
        # $0.25) — they match exactly, so whitelisting alone is enough and a
        # synth entry would only create a second place to keep in sync.
    }

    # ── Volcengine (ByteDance Ark — Doubao Seedance video) ────────────────
    # Reverse-whitelist for volcengine/* video SKUs. Source:
    #   https://www.volcengine.com/docs/82379/1544106 (Seedance 2.0 spec)
    #   https://www.volcengine.com/pricing (CNY/M-token tiers)
    # Both the dated official model ID (used by the Volcengine SDK by
    # default) and the date-less alias (carried by the LiteLLM source as
    # a long-lived shortcut) are whitelisted so deployments can pick
    # either form without falling outside this filter.
    VOLCENGINE_ALLOWED_KEYS = frozenset({
        # Dated official IDs
        "volcengine/doubao-seedance-2-0-260128",
        "volcengine/doubao-seedance-2-0-fast-260128",
        "volcengine/doubao-seedance-2-0-mini-260615",
        # Date-less aliases
        "volcengine/doubao-seedance-2-0",
        "volcengine/doubao-seedance-2-0-fast",
        "volcengine/doubao-seedance-2-0-mini",
        # Seedance 2.5 (date-less alias + dated snapshot)
        "volcengine/doubao-seedance-2-5",
        "volcengine/doubao-seedance-2-5-260628",
        # Seedance 2.5 Flash (2026-11-15): the alias the pricing page names
        # ("doubao-seedance-2.5-flash"). The dated ID joined the official
        # Model list by 2026-11-22 (480p / 720p, 4-30 s).
        "volcengine/doubao-seedance-2-5-flash",
        "volcengine/doubao-seedance-2-5-flash-261115",
        # Seedream image models — the NON-video volcengine SKUs (scope was
        # Seedance video only until 2026-09-17). Every dated ID and alias is
        # listed, so a consumer can pick any of them with its price filled in
        # instead of typing a model id by hand.
        # Seedream 5.5 (2026-11-13): the alias the pricing page names. The
        # dated ID joined the official Model list by 2026-11-22.
        "volcengine/doubao-seedream-5-5",
        "volcengine/doubao-seedream-5-5-261028",
        "volcengine/doubao-seedream-5-0-pro",
        "volcengine/doubao-seedream-5-0-pro-260628",
        "volcengine/doubao-seedream-5-0-flash",
        "volcengine/doubao-seedream-5-0-flash-260915",
        # RETIRED 2026-12-01: doubao-seedream-5-0-lite(-260128),
        # doubao-seedream-5-0(-260128) and doubao-seedream-4-5(-251128).
        # Volcengine's model deprecation notice: EOS 2026-11-24 14:00 (UTC+8),
        # system replacement "关停" (image models are not auto-migrated),
        # suggested replacement doubao-seedream-5-0-pro-260628. They are also
        # gone from the pricing page and the Model list. Do not re-add.
        # doubao-seedream-4-0-250828 stays: on EOS the platform swaps it to
        # doubao-seedream-4-0-20260415 at the same price. The byteplus/
        # siblings are separate SKUs and still sold.
        "volcengine/doubao-seedream-4-0",
        "volcengine/doubao-seedream-4-0-250828",
        # Seedream 4.0 (2026-11-27): the official Model list gives
        # doubao-seedream-4-0-260415 as the primary ID and -20260415 as its
        # alternate ("同时支持"), one model under two IDs at the same price.
        "volcengine/doubao-seedream-4-0-260415",
        "volcengine/doubao-seedream-4-0-20260415",
    })

    # Volcengine Seedance pre-stage. Upstream BerriAI/litellm/main does
    # not yet carry Seedance video entries (verified 2026-06-30: only
    # chat / embedding doubao SKUs are upstream). We synthesise the 6
    # video SKUs from the official Volcengine pricing page so the SaaS
    # catalogue can list them today; when upstream eventually publishes
    # these keys, the overlay merges on top with no shape change.
    #
    # Currency: USD/token. Volcengine officially bills per million
    # OUTPUT tokens in CNY (tiered by resolution and v2v); this catalogue
    # stores the USD/token equivalent at a fixed 1 USD = 7.0 CNY policy rate
    # (_CNY_USD_FX_RATE), so the figure shown and the figure charged
    # downstream agree.
    VOLCENGINE_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # Seedance 2.0 (standard) — all three resolution tiers active.
        # Price arg is the source CNY per million tokens; the helper
        # converts at the fixed 7.0 FX and rounds to 4 sig figs.
        "volcengine/doubao-seedance-2-0-260128": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(46),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(28),
            "output_cost_per_token_1080p": _cny_per_m_to_usd_per_token(51),
            "output_cost_per_token_1080p_with_input_video": _cny_per_m_to_usd_per_token(31),
            "output_cost_per_token_4k": _cny_per_m_to_usd_per_token(26),
            "output_cost_per_token_4k_with_input_video": _cny_per_m_to_usd_per_token(16),
        },
        "volcengine/doubao-seedance-2-0": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(46),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(28),
            "output_cost_per_token_1080p": _cny_per_m_to_usd_per_token(51),
            "output_cost_per_token_1080p_with_input_video": _cny_per_m_to_usd_per_token(31),
            "output_cost_per_token_4k": _cny_per_m_to_usd_per_token(26),
            "output_cost_per_token_4k_with_input_video": _cny_per_m_to_usd_per_token(16),
        },
        # Seedance 2.0 Fast — 720p only
        "volcengine/doubao-seedance-2-0-fast-260128": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(37),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(22),
        },
        "volcengine/doubao-seedance-2-0-fast": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(37),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(22),
        },
        # Seedance 2.0 Mini — 720p only
        "volcengine/doubao-seedance-2-0-mini-260615": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(23),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(14),
        },
        "volcengine/doubao-seedance-2-0-mini": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(23),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(14),
        },
        # Seedance 2.5 — 480P/720P + 1080P + 4K tiers. Source
        # docs.volcengine.com/docs/82379/2191775 (Tokens 抵扣规则 table):
        #   480P/720P: 无视频输入 0.070 元/千 = 70 CNY/M; 含视频输入 0.042 = 42.
        #   1080P:     无视频输入 0.077 元/千 = 77 CNY/M; 含视频输入 0.046 = 46.
        "volcengine/doubao-seedance-2-5": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.volcengine.com/docs/82379/2191775",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(70),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(42),
            "output_cost_per_token_1080p": _cny_per_m_to_usd_per_token(77),
            "output_cost_per_token_1080p_with_input_video": _cny_per_m_to_usd_per_token(46),
            # 4K: official since 2026-11-16 (pricing page 1544106, 视频生成模型
            # table: 输出视频分辨率为 4K 输入不含视频 31.00 / 输入包含视频 19.00
            # 元/M token). Replaces the earlier 39 / 24 estimate.
            "output_cost_per_token_4k": _cny_per_m_to_usd_per_token(31),
            "output_cost_per_token_4k_with_input_video": _cny_per_m_to_usd_per_token(19),
        },
        "volcengine/doubao-seedance-2-5-260628": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.volcengine.com/docs/82379/2191775",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(70),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(42),
            "output_cost_per_token_1080p": _cny_per_m_to_usd_per_token(77),
            "output_cost_per_token_1080p_with_input_video": _cny_per_m_to_usd_per_token(46),
            # 4K: official since 2026-11-16 (pricing page 1544106, 视频生成模型
            # table: 输出视频分辨率为 4K 输入不含视频 31.00 / 输入包含视频 19.00
            # 元/M token). Replaces the earlier 39 / 24 estimate.
            "output_cost_per_token_4k": _cny_per_m_to_usd_per_token(31),
            "output_cost_per_token_4k_with_input_video": _cny_per_m_to_usd_per_token(19),
        },
        # Seedance 2.5 Flash — 480P/720P only (the price examples mark 1080P
        # 不支持). Source: 视频生成模型 table of the pricing page, read
        # 2026-11-15: 输入不含视频 46.00, 输入包含视频 28.00 CNY/M.
        "volcengine/doubao-seedance-2-5-flash": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(46),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(28),
        },
        "volcengine/doubao-seedance-2-5-flash-261115": {
            "litellm_provider": "volcengine",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://www.volcengine.com/docs/82379/1544106",
            "output_cost_per_token": _cny_per_m_to_usd_per_token(46),
            "output_cost_per_token_with_input_video": _cny_per_m_to_usd_per_token(28),
        },
        # ── Seedream image generation ────────────────────────────────────
        # Billed PER IMAGE in CNY (元/张), not per token — a different shape
        # from every other volcengine SKU here, hence
        # _cny_per_image_to_usd_per_image rather than the per-token helper.
        # Same 7.0 policy FX, but EXACT division with no rounding: these
        # values are reconciled field-by-field against the downstream billing
        # table, which stores the unrounded quotient.
        #
        # Source: the 图片生成模型 table on
        # volcengine.com/docs/82379/1544106?lang=zh (read 2026-09-17). Key
        # NAMES follow the downstream Seedream cost calculator, because the
        # meaning of each key is defined by the code that reads it.
        #
        # ⚠️ output_cost_per_image IS THE FALLBACK, NOT THE HEADLINE PRICE.
        # The cost calculator reads it only when no banded key matches. For
        # the single-price SKUs (4-0, 5-0-flash) that makes it the
        # one and only price; for 5-0-pro the ≤1.5K band goes there. An
        # earlier version of this file put the >1.5K band in it under a
        # locally-invented name — the calculator saw one unrecognised flat
        # override plus three keys it had never heard of, took the branch
        # that discards its band table, and billed
        # 1024x1024 at 2x and ≤1.5K layer decomposition at 4x. Key names here
        # are not cosmetic; they are the contract.
        #
        # ⚠️ input_cost_per_image (5-0-pro only) is the MARGINAL rate:
        # Volcengine gives the first reference image free and charges ¥0.02
        # from the 2nd. The schema has no volume axis, so a single-image
        # request is over-billed by ¥0.02 (~$0.003). The other SKUs do not
        # bill reference images at all and deliberately carry NO
        # input_cost_per_image key — a 0.0 would be forwarded downstream as
        # an override of a field the calculator does not define.
        #
        # CNY source values: 5-0-pro 0.60 / 0.30 / 0.30 / 0.15 output and
        # 0.02 input; 5-0-flash 0.12; 4-0 0.20. (5-0, 5-0-lite and 4-5 were
        # retired 2026-12-01 after their EOS; see the allowlist.)
        # Seedream 5.5: template and source note at the top of the module.
        "volcengine/doubao-seedream-5-5": _SEEDREAM_5_5,
        "volcengine/doubao-seedream-5-5-261028": _SEEDREAM_5_5,
        "volcengine/doubao-seedream-5-0-pro-260628": _SEEDREAM_PRO,
        "volcengine/doubao-seedream-5-0-pro": _SEEDREAM_PRO,
        # Seedream 5.0 Flash (2026-09): the cheapest 5.0 tier, ¥0.12 per output
        # image, reference images free. Same bare output_cost_per_image key as
        # every single-price Seedream SKU, so no new contract.
        "volcengine/doubao-seedream-5-0-flash-260915": _SEEDREAM_FLAT_012,
        "volcengine/doubao-seedream-5-0-flash": _SEEDREAM_FLAT_012,
        "volcengine/doubao-seedream-4-0-250828": _SEEDREAM_FLAT_020,
        "volcengine/doubao-seedream-4-0-260415": _SEEDREAM_FLAT_020,
        "volcengine/doubao-seedream-4-0-20260415": _SEEDREAM_FLAT_020,
        "volcengine/doubao-seedream-4-0": _SEEDREAM_FLAT_020,
    }

    # ── BytePlus ModelArk (ByteDance Ark overseas — Dreamina Seedance) ────
    # Reverse-whitelist for byteplus/* video SKUs. BytePlus is the overseas
    # sibling of Volcengine: same underlying Ark platform, same model
    # generations, same YYMMDD version stamps — but a different brand
    # (Dreamina, not Doubao) and, crucially, a different tariff quoted in
    # USD natively. These are NOT the domestic volcengine/* prices run
    # through an FX rate; BytePlus list prices sit ~6-8% above the
    # CNY-derived domestic equivalents. Independent SKUs, no mirroring.
    #
    # Both the dated official ID and the date-less alias are whitelisted,
    # matching the VOLCENGINE_ALLOWED_KEYS convention so deployments can
    # address either form. Caveat: neither BytePlus's Model list
    # (docs.byteplus.com/en/docs/ModelArk/1330310) nor Volcengine's
    # domestic equivalent publishes the date-less aliases — they are a
    # catalogue convention of this project, not vendor-registered IDs.
    BYTEPLUS_ALLOWED_KEYS = frozenset({
        # Dated official IDs
        "byteplus/dreamina-seedance-2-5-260628",
        "byteplus/dreamina-seedance-2-5-flash-261115",
        "byteplus/dreamina-seedance-2-0-260128",
        "byteplus/dreamina-seedance-2-0-fast-260128",
        "byteplus/dreamina-seedance-2-0-mini-260615",
        # Date-less aliases
        "byteplus/dreamina-seedance-2-5",
        "byteplus/dreamina-seedance-2-5-flash",
        "byteplus/dreamina-seedance-2-0",
        "byteplus/dreamina-seedance-2-0-fast",
        "byteplus/dreamina-seedance-2-0-mini",
        # Seedream images (added 2026-11-11). Pro and Flash carry the "dola-"
        # prefix on both the pricing page and the Model list; the rest do not.
        # seedream-5-0-260128 is on the Model list but has no price, so it is
        # left out rather than priced by analogy.
        "byteplus/dola-seedream-5-5-261028",
        "byteplus/dola-seedream-5-5",
        "byteplus/dola-seedream-5-0-pro-260628",
        "byteplus/dola-seedream-5-0-pro",
        "byteplus/dola-seedream-5-0-flash-260915",
        "byteplus/dola-seedream-5-0-flash",
        "byteplus/seedream-5-0-lite-260128",
        "byteplus/seedream-5-0-lite",
        "byteplus/seedream-4-5-251128",
        "byteplus/seedream-4-5",
        "byteplus/seedream-4-0-250828",
        "byteplus/seedream-4-0",
    })

    # BytePlus Dreamina Seedance pre-stage. Upstream BerriAI/litellm/main
    # carries no Seedance entries at all (verified 2026-08-21: zero keys
    # matching /seedance/i), so these 8 SKUs are injected wholesale — same
    # mechanic as VOLCENGINE_SYNTH_DATA. When upstream eventually publishes
    # them the overlay merges on top with no shape change.
    #
    # Currency: USD/token, converted from the vendor's own USD/M figures by
    # _usd_per_m_to_usd_per_token. No FX step — do NOT route these through
    # _cny_per_m_to_usd_per_token.
    #
    # Source: docs.byteplus.com/en/docs/ModelArk/1544106 (online inference;
    # offline/flex inference is "Not supported yet" for the whole family).
    # Snapshot 2026-08-21. LIST prices, USD/M tokens:
    #
    #   SKU                   480p/720p      1080p         4K
    #   2.5                   10.70 / 6.40   11.70 / 7.00  4.70 / 2.90 (4K since 2026-11-16)
    #   2.0                    7.00 / 4.30    7.70 / 4.70  4.00 / 2.40
    #   2.0 fast               5.60 / 3.30    -            -
    #   2.0 mini               3.50 / 2.10    -            -
    #   (left = without video input, right = with video input)
    #
    # Deliberately LIST price, not the currently-discounted price. BytePlus
    # runs limited-time campaigns (docs.byteplus.com/en/docs/ModelArk/2630943)
    # where "N% of the list price" means pay N%: 2.5 1080p at 72% until
    # 2026-09-17, 2.0 fast at 75% and 2.0 mini at 40% until 2026-09-07. Those
    # discounts are conditional — pay-as-you-go only, prepaid resource packs
    # excluded, and they require an account balance or AI Savings Plan at the
    # USD 30 tier — so they are not a universal price. Storing list never
    # under-bills and needs no revert when a campaign lapses. (Contrast
    # ANTHROPIC_SYNTH_DATA, which does carry effective introductory prices —
    # that discount is unconditional and applies to every customer.)
    BYTEPLUS_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # Dreamina Seedance 2.5 — 480p/720p + 1080p + 4K (4K officially
        # priced since 2026-11-16, as on the domestic 2.5 table).
        "byteplus/dreamina-seedance-2-5-260628": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(10.70),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(6.40),
            "output_cost_per_token_1080p": _usd_per_m_to_usd_per_token(11.70),
            "output_cost_per_token_1080p_with_input_video": _usd_per_m_to_usd_per_token(7.00),
            # 4K: official since 2026-11-16 (pricing page 1544106: 4K $4.7
            # without input video / $2.9 with input video per M tokens).
            # Replaces the earlier 6.08 / 3.57 estimate.
            "output_cost_per_token_4k": _usd_per_m_to_usd_per_token(4.7),
            "output_cost_per_token_4k_with_input_video": _usd_per_m_to_usd_per_token(2.9),
        },
        "byteplus/dreamina-seedance-2-5": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(10.70),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(6.40),
            "output_cost_per_token_1080p": _usd_per_m_to_usd_per_token(11.70),
            "output_cost_per_token_1080p_with_input_video": _usd_per_m_to_usd_per_token(7.00),
            # 4K: official since 2026-11-16 (pricing page 1544106: 4K $4.7
            # without input video / $2.9 with input video per M tokens).
            # Replaces the earlier 6.08 / 3.57 estimate.
            "output_cost_per_token_4k": _usd_per_m_to_usd_per_token(4.7),
            "output_cost_per_token_4k_with_input_video": _usd_per_m_to_usd_per_token(2.9),
        },
        # Dreamina Seedance 2.0 (standard) — all three resolution tiers,
        # 4K officially priced.
        "byteplus/dreamina-seedance-2-0-260128": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(7.00),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(4.30),
            "output_cost_per_token_1080p": _usd_per_m_to_usd_per_token(7.70),
            "output_cost_per_token_1080p_with_input_video": _usd_per_m_to_usd_per_token(4.70),
            "output_cost_per_token_4k": _usd_per_m_to_usd_per_token(4.00),
            "output_cost_per_token_4k_with_input_video": _usd_per_m_to_usd_per_token(2.40),
        },
        "byteplus/dreamina-seedance-2-0": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(7.00),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(4.30),
            "output_cost_per_token_1080p": _usd_per_m_to_usd_per_token(7.70),
            "output_cost_per_token_1080p_with_input_video": _usd_per_m_to_usd_per_token(4.70),
            "output_cost_per_token_4k": _usd_per_m_to_usd_per_token(4.00),
            "output_cost_per_token_4k_with_input_video": _usd_per_m_to_usd_per_token(2.40),
        },
        # Dreamina Seedance 2.0 Fast — 480p/720p only.
        "byteplus/dreamina-seedance-2-0-fast-260128": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(5.60),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(3.30),
        },
        "byteplus/dreamina-seedance-2-0-fast": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(5.60),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(3.30),
        },
        # Dreamina Seedance 2.0 Mini — 480p/720p only.
        "byteplus/dreamina-seedance-2-0-mini-260615": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(3.50),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(2.10),
        },
        "byteplus/dreamina-seedance-2-0-mini": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(3.50),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(2.10),
        },
        # Dreamina Seedance 2.5 Flash — 480p/720p only (1080p marked not
        # supported in the price examples). Read 2026-11-15: no video input
        # $7.0, with video input $4.3 per M tokens; online inference only.
        "byteplus/dreamina-seedance-2-5-flash-261115": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(7.00),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(4.30),
        },
        "byteplus/dreamina-seedance-2-5-flash": {
            "litellm_provider": "byteplus",
            "mode": "video_generation",
            "max_input_tokens": 1024,
            "max_output_tokens": 1024,
            "source": "https://docs.byteplus.com/en/docs/ModelArk/1544106",
            "output_cost_per_token": _usd_per_m_to_usd_per_token(7.00),
            "output_cost_per_token_with_input_video": _usd_per_m_to_usd_per_token(4.30),
        },
        # ── Seedream images (per image, USD list price) ──────────────────
        # Templates and source notes beside the Volcengine ones at the top
        # of the module. Each dated ID and its alias share one object.
        "byteplus/dola-seedream-5-5-261028": _BYTEPLUS_SEEDREAM_5_5,
        "byteplus/dola-seedream-5-5": _BYTEPLUS_SEEDREAM_5_5,
        "byteplus/dola-seedream-5-0-pro-260628": _BYTEPLUS_SEEDREAM_PRO,
        "byteplus/dola-seedream-5-0-pro": _BYTEPLUS_SEEDREAM_PRO,
        "byteplus/dola-seedream-5-0-flash-260915": _BYTEPLUS_SEEDREAM_FLASH,
        "byteplus/dola-seedream-5-0-flash": _BYTEPLUS_SEEDREAM_FLASH,
        "byteplus/seedream-5-0-lite-260128": _BYTEPLUS_SEEDREAM_LITE,
        "byteplus/seedream-5-0-lite": _BYTEPLUS_SEEDREAM_LITE,
        "byteplus/seedream-4-5-251128": _BYTEPLUS_SEEDREAM_4_5,
        "byteplus/seedream-4-5": _BYTEPLUS_SEEDREAM_4_5,
        "byteplus/seedream-4-0-250828": _BYTEPLUS_SEEDREAM_4_0,
        "byteplus/seedream-4-0": _BYTEPLUS_SEEDREAM_4_0,
    }

    # ── new-api (aggregator gateway) ──────────────────────────────────────
    # new-api is a routing-layer aggregator: it exposes third-party models
    # under a unified surface. As a *provider* here it acts as a mirror
    # library — every new-api/<sku> entry is a duplicate of some already-
    # populated <vendor>/<sku> record, kept on a separate provider namespace
    # so downstream consumers can pick the gateway they call.
    #
    # Prices, context windows, capabilities, and modes are all copied at
    # synth time via apply_newapi_synth (which runs *after* every other
    # vendor synth), so the mirrored SKUs stay in lock-step with their
    # authoritative source without duplicated tariff bookkeeping.
    #
    # Extending: add both a new-api/<sku> whitelist entry AND a matching
    # NEWAPI_MIRROR_SOURCES row pointing at the source key.
    NEWAPI_ALLOWED_KEYS = frozenset({
        # Seedance video (mirrors volcengine/doubao-seedance-*)
        "new-api/doubao-seedance-2-0",
        "new-api/doubao-seedance-2-0-fast",
        "new-api/doubao-seedance-2-0-mini",
        "new-api/doubao-seedance-2-0-260128",
        "new-api/doubao-seedance-2-0-fast-260128",
        "new-api/doubao-seedance-2-0-mini-260615",
        "new-api/doubao-seedance-2-5",
        "new-api/doubao-seedance-2-5-260628",
        "new-api/doubao-seedance-2-5-flash",
        "new-api/doubao-seedance-2-5-flash-261115",
    })

    # Map new-api/<sku> → authoritative source key (after all other synths run).
    # Every whitelisted new-api key MUST appear here; unmapped keys drop out.
    NEWAPI_MIRROR_SOURCES: dict[str, str] = {
        "new-api/doubao-seedance-2-0":              "volcengine/doubao-seedance-2-0",
        "new-api/doubao-seedance-2-0-fast":         "volcengine/doubao-seedance-2-0-fast",
        "new-api/doubao-seedance-2-0-mini":         "volcengine/doubao-seedance-2-0-mini",
        "new-api/doubao-seedance-2-0-260128":       "volcengine/doubao-seedance-2-0-260128",
        "new-api/doubao-seedance-2-0-fast-260128":  "volcengine/doubao-seedance-2-0-fast-260128",
        "new-api/doubao-seedance-2-0-mini-260615":  "volcengine/doubao-seedance-2-0-mini-260615",
        "new-api/doubao-seedance-2-5":              "volcengine/doubao-seedance-2-5",
        "new-api/doubao-seedance-2-5-260628":       "volcengine/doubao-seedance-2-5-260628",
        "new-api/doubao-seedance-2-5-flash":        "volcengine/doubao-seedance-2-5-flash",
        "new-api/doubao-seedance-2-5-flash-261115": "volcengine/doubao-seedance-2-5-flash-261115",
    }

    # ── ecloud_aicc (aggregator gateway) ──────────────────────────────────
    # Same mirror-provider model as new-api: each ecloud_aicc/<sku> record
    # is a full copy of an authoritative <vendor>/<sku> with only
    # litellm_provider re-labelled. See apply_ecloud_aicc_synth for the
    # mechanic; NEWAPI's docstring above covers the shared rationale.
    #
    # Extending: append a whitelist entry AND a matching
    # ECLOUD_AICC_MIRROR_SOURCES row pointing at the source key.
    ECLOUD_AICC_ALLOWED_KEYS = frozenset({
        # Seedance video (mirrors volcengine/doubao-seedance-*)
        "ecloud_aicc/doubao-seedance-2-0",
        "ecloud_aicc/doubao-seedance-2-0-fast",
        "ecloud_aicc/doubao-seedance-2-0-mini",
        "ecloud_aicc/doubao-seedance-2-0-260128",
        "ecloud_aicc/doubao-seedance-2-0-fast-260128",
        "ecloud_aicc/doubao-seedance-2-0-mini-260615",
        "ecloud_aicc/doubao-seedance-2-5",
        "ecloud_aicc/doubao-seedance-2-5-260628",
        "ecloud_aicc/doubao-seedance-2-5-flash",
        "ecloud_aicc/doubao-seedance-2-5-flash-261115",
    })

    # Map ecloud_aicc/<sku> → authoritative source key.
    ECLOUD_AICC_MIRROR_SOURCES: dict[str, str] = {
        "ecloud_aicc/doubao-seedance-2-0":              "volcengine/doubao-seedance-2-0",
        "ecloud_aicc/doubao-seedance-2-0-fast":         "volcengine/doubao-seedance-2-0-fast",
        "ecloud_aicc/doubao-seedance-2-0-mini":         "volcengine/doubao-seedance-2-0-mini",
        "ecloud_aicc/doubao-seedance-2-0-260128":       "volcengine/doubao-seedance-2-0-260128",
        "ecloud_aicc/doubao-seedance-2-0-fast-260128":  "volcengine/doubao-seedance-2-0-fast-260128",
        "ecloud_aicc/doubao-seedance-2-0-mini-260615":  "volcengine/doubao-seedance-2-0-mini-260615",
        "ecloud_aicc/doubao-seedance-2-5":              "volcengine/doubao-seedance-2-5",
        "ecloud_aicc/doubao-seedance-2-5-260628":       "volcengine/doubao-seedance-2-5-260628",
        "ecloud_aicc/doubao-seedance-2-5-flash":        "volcengine/doubao-seedance-2-5-flash",
        "ecloud_aicc/doubao-seedance-2-5-flash-261115": "volcengine/doubao-seedance-2-5-flash-261115",
    }

    # DEEPSEEK_SYNTH_DATA / apply_deepseek_synth RETIRED 2026-09-04.
    #
    # The overlay existed because upstream trailed the 2026-08 V4 tariff and
    # pinned max_output_tokens at 8192. Both gaps are closed: upstream now
    # carries every field of api-docs.deepseek.com/quick_start/pricing
    # verbatim (re-read live 2026-09-04), so the overlay was not merely
    # redundant — it was WRONG in two directions:
    #
    #   1. Under-billing. The official page is now denominated in USD, not
    #      CNY. Our CNY→USD derivation at the 7.0 policy rate produced
    #      $0.4286/M input where DeepSeek publishes $0.44 — DeepSeek's own
    #      implied rate is 6.818, not 7.0. Every V4 input/output token was
    #      billed ~2.7% light. Read the vendor's published USD value; do not
    #      derive it from a CNY figure through our FX policy.
    #   2. Wrong context. The overlay pinned max_output_tokens=384000, a
    #      decimal reading of the page's "384K". Upstream has 393216
    #      (384 x 1024), which is what the API actually accepts.
    #
    # This is the third overlay to rot this way (see the gpt-5.6 flex and
    # claude-sonnet-5 introductory entries). Delete overlays once upstream
    # catches up.
    #
    # Peak vs off-peak still holds and still needs no overlay: DeepSeek
    # halves every rate outside 01:00-04:00 / 06:00-10:00 UTC Mon-Fri, and
    # upstream carries the PEAK tariff — the ceiling, so we never under-bill.
    # Off-peak is exactly 0.5x if a time-of-day axis is ever added.

    # ── Anthropic overlays ────────────────────────────────────────────────
    # Two entry kinds may live here (see apply_anthropic_synth): a partial
    # overlay patching an upstream entry, or a complete pre-staged record
    # (carries `litellm_provider`) for a model not yet on BerriAI upstream.
    #
    # Retired, because upstream caught up (the rule for every overlay here):
    #
    #   claude-sonnet-5 introductory price — retired 2026-09-01. Anthropic made
    #     the $2 / $10 rate permanent and upstream carries it verbatim.
    #   claude-opus-5, claude-mythos-5, claude-mythos-5-1 — retired 2026-09-30.
    #     Pre-staged while absent upstream; upstream now carries all three and
    #     matched every one of their 25-26 fields exactly, prices and
    #     capability flags alike (checked against BerriAI/litellm@d098b02).
    #     Keeping them would have pinned those capability flags at their
    #     2026-06/09 state — the silent drift capability_check.py now blocks.
    #
    # Anthropic prices still worth knowing, all flowing from upstream: Mythos
    # 5.1 and Fable 5.1 cache-read at 0.025x base input ($0.25), Opus 5.5 at
    # 0.05x ($0.20), everything else 0.1x — per the pricing-page footnote.
    ANTHROPIC_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # Fast mode is no longer offered on Opus 4.8. platform.claude.com/docs/
        # en/build-with-claude/fast-mode (2026-12-01) lists only Fable 5.2,
        # Mythos 5.2, Opus 5.5 and Opus 5, and the fast-mode price table has
        # no Opus 4.8 row. Upstream main already sets both flags false and
        # drops the "fast" multiplier; the pinned snapshot does not. Retire
        # this overlay at the next pin bump.
        "claude-opus-4-8": {
            "supports_fast_mode": False,
            "supports_speed": False,
            "provider_specific_entry": {"us": 1.1},
        },
        # Same page, same list: Opus 4.6 is not offered fast mode either. The
        # pinned upstream sets supports_speed true (no fast_mode flag, no
        # "fast" multiplier). claude-opus-4-6-20260205 inherits the flag via
        # CAPABILITY_MIRRORS. Retire with the Opus 4.8 overlay.
        "claude-opus-4-6": {"supports_speed": False},
    }

    # Google / Gemini overlays. Two kinds, same as the other providers:
    # complete pre-staged records for models newly on ai.google.dev but not
    # yet upstream (injected wholesale), and partial overlays patching a
    # field upstream gets wrong. Prices from ai.google.dev/gemini-api/docs/
    # pricing.
    #
    # RETIRED 2026-09-14 after a full audit of all 20 gemini/* entries
    # against the official pricing page:
    #
    #   gemini/gemini-3.6-flash — DELETED. It pinned $1.50 in / $7.50 out /
    #     $0.15 cache, DOUBLE the real rate, and had been OVER-billing ever
    #     since upstream picked the model up. The page reads "$0.75 through
    #     December 31, 2026. $1.50 starting January 1, 2027" — the overlay
    #     captured the second sentence. Upstream carries $0.75 / $3.75 /
    #     $0.075, matching 3.7-flash and 3.8-flash, which share the same
    #     time-boxed tariff. (It also had max_output_tokens 65535 for
    #     upstream's 65536.)
    #
    #   gemini/gemini-3.5-flash-lite — DELETED. Byte-identical to upstream
    #     on every field; pure redundancy.
    #
    # ⚠️ WHEN A VENDOR PUBLISHES A DATED PRICE CHANGE, STORE THE RATE IN
    # EFFECT TODAY AND SCHEDULE A RE-CHECK — never pre-load the future one.
    # An overlay cannot know what day it is, so a future price written today
    # is simply a wrong price until the switchover. gemini-3.7-flash and
    # gemini-3.8-flash carry the same 2027-01-01 increase and deliberately
    # have no overlay at all: upstream already tracks the effective rate.
    #
    #   gemini/gemini-3.1-flash-lite-image — overlay retired 2026-09-30. It
    #     had shrunk to one flag, supports_function_calling=False, because
    #     upstream said True against the model page's "Not supported".
    #     Upstream has since corrected it to False, so the override became
    #     redundant and was removed.
    GOOGLE_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # Gemini 4 Argon — the introductory rate ended on 2026-11-30. The
        # pricing page ("$2.00 through November 30, 2026. $4.00 starting
        # December 1, 2026"), re-checked 2026-12-01, per M: Standard $4 / $20
        # / $0.20 cached; Batch and Flex $2 / $10 / $0.10; Priority $7.20 /
        # $36 / $0.36. Search and Maps grounding unchanged at $14 / 1K.
        # The pinned upstream snapshot already carries this key at the old
        # rate, so a PRESTAGED record (injected only when the key is absent)
        # cannot change it; this overlay does. Delete it once a pin bump
        # brings in upstream's doubled rate (capability_check then reports
        # these fields as redundant).
        "gemini/gemini-4-argon": {
            "input_cost_per_token": 4e-06,
            "input_cost_per_token_batches": 2e-06,
            "input_cost_per_token_flex": 2e-06,
            "input_cost_per_token_priority": 7.2e-06,
            "output_cost_per_token": 2e-05,
            "output_cost_per_reasoning_token": 2e-05,
            "output_cost_per_token_batches": 1e-05,
            "output_cost_per_token_flex": 1e-05,
            "output_cost_per_token_priority": 3.6e-05,
            "cache_read_input_token_cost": 2e-07,
            "cache_read_input_token_cost_batches": 1e-07,
            "cache_read_input_token_cost_flex": 1e-07,
            "cache_read_input_token_cost_priority": 3.6e-07,
        },
        # Gemini Decision 1 — Google's decision model for the Decisions API:
        # typed questions (yes/no, choice, score) over text, images, video,
        # audio and PDFs, answered with calibrated probabilities and ZERO
        # output tokens. Pricing page (2026-11-14): $0.10 per M input tokens
        # for every modality, output "Not applicable (0 output tokens)", no
        # context caching, Batch not supported. Model page: input token limit
        # 262,144, up to 1,000 questions per request.
        #
        # mode is "evaluation", the catalogue's decision-model mode (type
        # "decision", like TypeSafe Jev), by decision (2026-11-14). Upstream
        # main calls it "decisions", which this catalogue does not support, so
        # the entry is a full record that stays authoritative for `mode` after
        # a pin bump brings the upstream key in.
        #
        # ⚠️ ON THE PIN BUMP THAT BRINGS THIS KEY IN, DO NOT DELETE THE ENTRY.
        # capability_check will report the four supports_* flags as
        # "redundant" (upstream main sets them identically): delete those
        # flags and keep `mode`. Dropping the whole entry hands the key back
        # to upstream's "decisions" mode, which SUPPORTED_MODES rejects, and
        # the model vanishes from the export (the decision-routes test in
        # tests/ would then fail on the missing key).
        "gemini/gemini-decision-1": {
            "litellm_provider": "gemini",
            "mode": "evaluation",
            "max_input_tokens": 262144,
            "source": "https://ai.google.dev/gemini-api/docs/pricing",
            "supported_endpoints": ["/v1/decisions"],
            "input_cost_per_token": 1e-07,
            "output_cost_per_token": 0.0,
            "supports_vision": True,
            "supports_audio_input": True,
            "supports_video_input": True,
            "supports_pdf_input": True,
        },
        # Upstream invented a 2026-10-29 shutdown. Google's changelog
        # (2026-10-06): "The gemini-3.1-flash-image model is deprecated (no
        # shutdown date announced). Migrate to gemini-nano-banana-2.1." The
        # deprecations page agrees: "No shutdown date announced". A false date
        # three weeks out would push operators off a live model early.
        "gemini/gemini-3.1-flash-image": {
            "deprecation_date": None,
            # Upstream's $0.045 is the 0.5K price. Every other Gemini image
            # entry stores the 1K price here: "$0.067 per 1K image".
            "output_cost_per_image": 0.067,
        },
        # Both flags are wrong upstream AND were wrong in the export before —
        # identical on both sides, so the drift report could not see them.
        # Found by re-reading the capability table, not by diffing.
        "gemini/gemini-2.5-flash-image": {
            "supports_prompt_caching": False,  # "Caching: Not supported"
            "supports_pdf_input": False,  # "Inputs: Image and Text"
            # Pricing page (2026-11-12): Batch "$0.0195 per image", Priority
            # "$0.0702 per image", at 1290 tokens per image: $15 and $54 per M
            # image tokens (upstream main's values). Flex is also $0.0195 but
            # has no upstream image-token field, so it bills at Standard.
            "output_cost_per_image_token_batches": 1.5e-05,
            "output_cost_per_image_token_priority": 5.4e-05,
        },
        # Batch "Context caching price $0.015" (2026-11-12); Flex stays $0.02.
        "gemini/gemini-3.5-flash-lite": {
            "cache_read_input_token_cost_batches": 1.5e-08,
        },
        # Flex prompts over 200K (pricing page, 2026-11-12). Upstream main
        # carries these; the pinned snapshot has Batch and Priority only.
        "gemini/gemini-3.1-pro-preview": {
            "input_cost_per_token_above_200k_tokens_flex": 2e-06,
            "output_cost_per_token_above_200k_tokens_flex": 9e-06,
            "cache_read_input_token_cost_above_200k_tokens_flex": 4e-07,
        },
        # The model page documents "Thinking: Supported (minimal and high)";
        # upstream leaves the minimal flag undefined, so LiteLLM would reject
        # reasoning_effort="minimal" for a model that accepts it. Allowlisted.
        "gemini/gemini-3.1-flash-lite-image": {
            "supports_minimal_reasoning_effort": True,
        },
    }

    # Price fields that upstream carries but the pricing page does not
    # publish. apply_google_unpublished_prices drops them, so a consumer
    # bills that tier at Standard (or, for a cache-read rate, bills the
    # tokens as plain input) rather than at an unpublished rate. Remove a
    # field from here once the page prices it.
    #   Service tiers, checked 2026-12-06:
    #   gemini-3-pro-image: Standard tab only, but "Text input and output is
    #     priced the same as Gemini 3.1 Pro", whose Batch / Flex / Priority
    #     text rates ($1 / $6, $1 / $6, $3.60 / $21.60) match upstream and
    #     stay. Only the Batch image-token rate has no published source.
    #   gemini-3.1-flash-image: Standard tab only, no cross-reference, so
    #     every Batch field goes.
    #   Cache reads, checked 2026-12-08:
    #   gemini-2.5-flash-image: no tab (Standard, Batch, Flex, Priority) has
    #     a context caching row, and the model page says "Caching: Not
    #     supported" (supports_prompt_caching is already False, see
    #     GOOGLE_SYNTH_DATA). Upstream's $0.03 per M cache read goes.
    #   Audio input, checked 2026-12-08:
    #   gemini-2.5-flash-image: every tab prices input as "(text / image)"
    #     and the model page lists "Inputs: Image and Text", so upstream's
    #     $1 per M audio-token rate has no source and goes.
    GOOGLE_UNPUBLISHED_PRICE_FIELDS: dict[str, tuple[str, ...]] = {
        "gemini/gemini-2.5-flash-image": (
            "cache_read_input_token_cost",
            "input_cost_per_audio_token",
        ),
        "gemini/gemini-3-pro-image": (
            "output_cost_per_image_token_batches",
        ),
        "gemini/gemini-3.1-flash-image": (
            "input_cost_per_token_batches",
            "output_cost_per_token_batches",
            "output_cost_per_image_token_batches",
        ),
    }

    # Deprecated Gemini endpoints that Google keeps serving by routing them to
    # a newer model (changelog and deprecations page, 2026-10-08): "API
    # requests to gemini-3.5-flash are automatically routed to
    # gemini-3.6-flash", likewise 3.7 -> 3.8; "the endpoint is not shutting
    # down". The pricing page no longer lists either source. Google states no
    # billing rule for these two, but for every other routed model it bills
    # the target ("billed at Gemini 3.8 Flash rates"), so each source carries
    # its target's price fields. apply_google_routed_prices copies them.
    #
    # From 2026-12-01 (deprecations page): "all API requests to
    # gemini-2.5-pro will automatically route to gemini-3.8-flash and be
    # billed at Gemini 3.8 Flash rates"; gemini-2.5-flash routes to
    # gemini-3.5-flash-lite, "billed at Gemini 3.5 Flash-Lite rates".
    # gemini-2.5-flash-lite is not deprecated and keeps its own price.
    GOOGLE_ROUTED_PRICE_SOURCES: dict[str, str] = {
        "gemini/gemini-3.5-flash": "gemini/gemini-3.6-flash",
        "gemini/gemini-3.7-flash": "gemini/gemini-3.8-flash",
        "gemini/gemini-2.5-pro": "gemini/gemini-3.8-flash",
        "gemini/gemini-2.5-flash": "gemini/gemini-3.5-flash-lite",
    }

    # ── Pre-staged models (any provider) ──────────────────────────────────
    # Complete records for models a vendor has published but the PINNED
    # upstream does not carry yet, each copied from a newer upstream commit
    # and checked against the vendor. apply_prestaged injects a record ONLY
    # when the key is absent, so the moment a pin bump brings the model in,
    # upstream's record wins and this entry is inert — delete it then. Unlike
    # the *_SYNTH_DATA overlays this can never pin a stale price over a newer
    # upstream one. Overlays still apply on top (they run after this step).
    #
    # gpt-6.1-terra — copied from upstream main (c905cd0, 2026-10-27) without
    # bumping the pin, and checked on 2026-10-27 against
    # developers.openai.com/api/docs/models/gpt-6.1-terra and the pricing
    # page: $1.00 in / $0.05 cached / $5.00 out; cache writes $1.25 for
    # 30-minute retention and $2.50 for 12-hour (..._above_12hr); >272K is
    # 2x input and cache, 1.5x output; Batch and Flex 50% off; Fast 2x
    # (upstream's *_priority); regional processing +10%. Effort none / low /
    # medium / high / xhigh / max; text and image in; function calling,
    # structured outputs, web search, tool search, computer use. Upstream
    # stores max_input_tokens 922,000; OPENAI_SYNTH_DATA overlays the
    # 1,050,000 context window like the rest of the GPT-6 family.
    #
    # gpt-image-2.6-sunburst / -flare — copied from upstream main (5085022,
    # 2026-11-06) without bumping the pin, and checked on 2026-11-06 against
    # both model pages and the pricing page: image $8 in / $2 cached / $30
    # out, text $5 in / $1.25 cached, the same tariff as GPT Image 2.5. Batch
    # is "Not supported" on both model pages and the Batch table has no 2.6
    # rows, so unlike 2.5 neither carries *_batches prices.
    #
    # claude-fable-5-2 — copied from upstream main (9e80943, 2026-11-10)
    # and checked against platform.claude.com pricing: $8 in / $40 out,
    # cache writes $10 (5m) / $16 (1h), cache hits $0.20 (0.025x, the 5.1
    # tier's multiplier), Batch $4 / $20, fast mode $16 / $80 (2x).
    # claude-mythos-5-2 — same tariff on the same page ("limited
    # availability"), fast mode on the Claude API too. Upstream has only
    # Bedrock keys for it, so this record is fable-5-2's minus
    # supports_web_search: upstream's own 5.1 pair differs in exactly that
    # flag. Delete both when a pin bump brings them in.
    #
    # gpt-6.2-astra / gpt-6.2-sol / gpt-6.2-astra-law — copied from upstream
    # main (1b07f26, 2026-11-18) without bumping the pin, and checked on
    # 2026-11-18 against the pricing page and the 6.2 Astra / 6.2 Sol model
    # pages. Per M, short context (<=272K) / long context (>272K, input and
    # cache x2, output x1.5):
    #   • 6.2 Astra: $8 in / $0.40 cached / $40 out; cache writes $10
    #     (30-minute) and $20 (12-hour); long $16 / $0.80 / $60.
    #   • 6.2 Sol: $2 / $0.10 / $10; cache writes $2.50 / $5; long $4 /
    #     $0.20 / $15.
    #   • Batch 50% off; Fast (upstream's *_priority) 2x; Ultrafast 3x
    #     "through February 28, 2027", 6x from March 1, 2027 — today's 3x is
    #     stored (dated-price rule). Neither is listed in the Flex table, so
    #     neither carries *_flex prices. Regional processing +10%.
    #   • 6.2 Astra Law: the "Legal model configurations" row, same tariff as
    #     6.2 Astra (promotional, "at least through December 31, 2026"); it
    #     has no model page and no Batch / Fast / Ultrafast rows, so like
    #     gpt-6-astra-law it carries the standard and long-context tariff only
    #     and keeps upstream's capability flags.
    # Upstream's fedramp_uplift_multiplier is left out, as for the rest of
    # the family until the next pin bump. Delete all three when a pin bump
    # brings them in.
    #
    # gpt-6.2-astra-healthcare / gpt-6.2-sol-healthcare /
    # gpt-6-astra-healthcare / gpt-6.1-sol-healthcare — copied from upstream
    # main (2026-11-25) without bumping the pin, and checked on 2026-11-25
    # against the pricing page's healthcare rows (promotional, "available at
    # least through December 31, 2026"). Per M, short context (<=272K) /
    # long context (>272K):
    #   • 6.2 Astra Healthcare: $8 in / $0.40 cached / $40 out; cache writes
    #     $10 (30-minute) / $20 (12-hour); long $16 / $0.80 / $60, writes
    #     $20 / $40 — the same tariff as 6.2 Astra.
    #   • 6.2 Sol Healthcare: $2 / $0.10 / $10; writes $2.50 / $5; long $4 /
    #     $0.20 / $15, writes $5 / $10 — the same tariff as 6.2 Sol.
    #   • Astra Healthcare: $10 / $1.00 / $50; long $20 / $2.00 / $75; no
    #     cache-write columns — the same tariff as gpt-6-astra-law.
    #   • 6.1 Sol Healthcare: $2 / $0.10 / $10; long $4 / $0.20 / $15; no
    #     cache-write columns.
    #   • Fast (upstream's *_priority) is 2x every row, as the page's Fast
    #     table lists. No Batch, Flex or Ultrafast rows, so no such fields.
    # Unlike the Law configurations, upstream lists these as Responses-only
    # (mode "responses", /v1/responses); that is kept. No model pages, so
    # like the Law rows they keep upstream's 922,000 max_input_tokens.
    # fedramp_uplift_multiplier is left out as for the rest of the family.
    # Delete all four when a pin bump brings them in.
    #
    # gpt-6.3-astra — copied from upstream main (2026-12-12) without bumping
    # the pin, and checked on 2026-12-12 against the pricing page and the
    # 6.3 Astra model page. Per M, short context (<=272K) / long (>272K):
    # $8 in / $0.40 cached / $40 out, cache writes $10 (30-minute) / $20
    # (12-hour); long $16 / $0.80 / $60, writes $20 / $40 — the 6.2 Astra
    # tariff. Batch 50% off, Fast (upstream's *_priority) 2x. Unlike 6.2
    # Astra it has no Ultrafast row ("doesn't support Ultrafast mode") and
    # no Flex row, so it carries neither. Audio input is billed at the text
    # input rate ($8 / $0.40 cached), so no separate audio fields.
    #
    # gpt-6.3-astra-healthcare / gpt-6.1-terra-healthcare /
    # gpt-6-luna-healthcare — new healthcare rows on the pricing page,
    # checked on 2026-12-12 (promotional, "available at least through
    # December 31, 2026"). Upstream does not carry them yet, so each record
    # is its base model's record with the healthcare shape used by the four
    # configurations above (Responses-only, 922,000 max_input_tokens, no
    # Batch / Flex / Ultrafast fields) and the page's prices. Per M, short /
    # long context, cache writes 30-minute / 12-hour:
    #   • 6.3 Astra Healthcare: $8 / $0.40 / $40, writes $10 / $20; long
    #     $16 / $0.80 / $60, writes $20 / $40.
    #   • 6.1 Terra Healthcare: $1 / $0.05 / $5, writes $1.25 / $2.50; long
    #     $2 / $0.10 / $7.50, writes $2.50 / $5.
    #   • 6 Luna Healthcare: $0.10 / $0.01 / $0.50, writes $0.125 / $0.25;
    #     long $0.20 / $0.02 / $0.75, writes $0.25 / $0.50.
    #   • Fast is 2x every row's input / output / cached, as the page's Fast
    #     table lists (no cache-write columns there, so no such fields).
    # Delete each when a pin bump brings it in.
    PRESTAGED: dict[str, dict[str, Any]] = {
        "gpt-6.2-astra": {
            "cache_creation_input_token_cost": 1e-05,
            "cache_creation_input_token_cost_above_12hr": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 4e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_batches": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_priority": 8e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_ultrafast": 0.00012,
            "cache_creation_input_token_cost_above_12hr_batches": 1e-05,
            "cache_creation_input_token_cost_above_12hr_priority": 4e-05,
            "cache_creation_input_token_cost_above_12hr_ultrafast": 6e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 2e-05,
            "cache_creation_input_token_cost_above_272k_tokens_batches": 1e-05,
            "cache_creation_input_token_cost_above_272k_tokens_priority": 4e-05,
            "cache_creation_input_token_cost_above_272k_tokens_ultrafast": 6e-05,
            "cache_creation_input_token_cost_batches": 5e-06,
            "cache_creation_input_token_cost_priority": 2e-05,
            "cache_creation_input_token_cost_ultrafast": 3e-05,
            "cache_read_input_token_cost": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens": 8e-07,
            "cache_read_input_token_cost_above_272k_tokens_batches": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 1.6e-06,
            "cache_read_input_token_cost_above_272k_tokens_ultrafast": 2.4e-06,
            "cache_read_input_token_cost_batches": 2e-07,
            "cache_read_input_token_cost_priority": 8e-07,
            "cache_read_input_token_cost_ultrafast": 1.2e-06,
            "input_cost_per_token": 8e-06,
            "input_cost_per_token_above_272k_tokens": 1.6e-05,
            "input_cost_per_token_above_272k_tokens_batches": 8e-06,
            "input_cost_per_token_above_272k_tokens_priority": 3.2e-05,
            "input_cost_per_token_above_272k_tokens_ultrafast": 4.8e-05,
            "input_cost_per_token_batches": 4e-06,
            "input_cost_per_token_priority": 1.6e-05,
            "input_cost_per_token_ultrafast": 2.4e-05,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "chat",
            "output_cost_per_token": 4e-05,
            "output_cost_per_token_above_272k_tokens": 6e-05,
            "output_cost_per_token_above_272k_tokens_batches": 3e-05,
            "output_cost_per_token_above_272k_tokens_priority": 0.00012,
            "output_cost_per_token_above_272k_tokens_ultrafast": 0.00018,
            "output_cost_per_token_batches": 2e-05,
            "output_cost_per_token_priority": 8e-05,
            "output_cost_per_token_ultrafast": 0.00012,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/chat/completions", "/v1/batch", "/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.2-sol": {
            "cache_creation_input_token_cost": 2.5e-06,
            "cache_creation_input_token_cost_above_12hr": 5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 1e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_batches": 5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_priority": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_ultrafast": 3e-05,
            "cache_creation_input_token_cost_above_12hr_batches": 2.5e-06,
            "cache_creation_input_token_cost_above_12hr_priority": 1e-05,
            "cache_creation_input_token_cost_above_12hr_ultrafast": 1.5e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 5e-06,
            "cache_creation_input_token_cost_above_272k_tokens_batches": 2.5e-06,
            "cache_creation_input_token_cost_above_272k_tokens_priority": 1e-05,
            "cache_creation_input_token_cost_above_272k_tokens_ultrafast": 1.5e-05,
            "cache_creation_input_token_cost_batches": 1.25e-06,
            "cache_creation_input_token_cost_priority": 5e-06,
            "cache_creation_input_token_cost_ultrafast": 7.5e-06,
            "cache_read_input_token_cost": 1e-07,
            "cache_read_input_token_cost_above_272k_tokens": 2e-07,
            "cache_read_input_token_cost_above_272k_tokens_batches": 1e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens_ultrafast": 6e-07,
            "cache_read_input_token_cost_batches": 5e-08,
            "cache_read_input_token_cost_priority": 2e-07,
            "cache_read_input_token_cost_ultrafast": 3e-07,
            "input_cost_per_token": 2e-06,
            "input_cost_per_token_above_272k_tokens": 4e-06,
            "input_cost_per_token_above_272k_tokens_batches": 2e-06,
            "input_cost_per_token_above_272k_tokens_priority": 8e-06,
            "input_cost_per_token_above_272k_tokens_ultrafast": 1.2e-05,
            "input_cost_per_token_batches": 1e-06,
            "input_cost_per_token_priority": 4e-06,
            "input_cost_per_token_ultrafast": 6e-06,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "chat",
            "output_cost_per_token": 1e-05,
            "output_cost_per_token_above_272k_tokens": 1.5e-05,
            "output_cost_per_token_above_272k_tokens_batches": 7.5e-06,
            "output_cost_per_token_above_272k_tokens_priority": 3e-05,
            "output_cost_per_token_above_272k_tokens_ultrafast": 4.5e-05,
            "output_cost_per_token_batches": 5e-06,
            "output_cost_per_token_priority": 2e-05,
            "output_cost_per_token_ultrafast": 3e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/chat/completions", "/v1/batch", "/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.2-astra-law": {
            "cache_creation_input_token_cost": 1e-05,
            "cache_creation_input_token_cost_above_12hr": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 4e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 2e-05,
            "cache_read_input_token_cost": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens": 8e-07,
            "input_cost_per_token": 8e-06,
            "input_cost_per_token_above_272k_tokens": 1.6e-05,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "chat",
            "output_cost_per_token": 4e-05,
            "output_cost_per_token_above_272k_tokens": 6e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/chat/completions", "/v1/batch", "/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.2-astra-healthcare": {
            "cache_creation_input_token_cost": 1e-05,
            "cache_creation_input_token_cost_above_12hr": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 4e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 2e-05,
            "cache_read_input_token_cost": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens": 8e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 1.6e-06,
            "cache_read_input_token_cost_priority": 8e-07,
            "input_cost_per_token": 8e-06,
            "input_cost_per_token_above_272k_tokens": 1.6e-05,
            "input_cost_per_token_above_272k_tokens_priority": 3.2e-05,
            "input_cost_per_token_priority": 1.6e-05,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "responses",
            "output_cost_per_token": 4e-05,
            "output_cost_per_token_above_272k_tokens": 6e-05,
            "output_cost_per_token_above_272k_tokens_priority": 0.00012,
            "output_cost_per_token_priority": 8e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.2-sol-healthcare": {
            "cache_creation_input_token_cost": 2.5e-06,
            "cache_creation_input_token_cost_above_12hr": 5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 1e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 5e-06,
            "cache_read_input_token_cost": 1e-07,
            "cache_read_input_token_cost_above_272k_tokens": 2e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 4e-07,
            "cache_read_input_token_cost_priority": 2e-07,
            "input_cost_per_token": 2e-06,
            "input_cost_per_token_above_272k_tokens": 4e-06,
            "input_cost_per_token_above_272k_tokens_priority": 8e-06,
            "input_cost_per_token_priority": 4e-06,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "responses",
            "output_cost_per_token": 1e-05,
            "output_cost_per_token_above_272k_tokens": 1.5e-05,
            "output_cost_per_token_above_272k_tokens_priority": 3e-05,
            "output_cost_per_token_priority": 2e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6-astra-healthcare": {
            "cache_read_input_token_cost": 1e-06,
            "cache_read_input_token_cost_above_272k_tokens": 2e-06,
            "cache_read_input_token_cost_above_272k_tokens_priority": 4e-06,
            "cache_read_input_token_cost_priority": 2e-06,
            "input_cost_per_token": 1e-05,
            "input_cost_per_token_above_272k_tokens": 2e-05,
            "input_cost_per_token_above_272k_tokens_priority": 4e-05,
            "input_cost_per_token_priority": 2e-05,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "responses",
            "output_cost_per_token": 5e-05,
            "output_cost_per_token_above_272k_tokens": 7.5e-05,
            "output_cost_per_token_above_272k_tokens_priority": 0.00015,
            "output_cost_per_token_priority": 0.0001,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.1-sol-healthcare": {
            "cache_read_input_token_cost": 1e-07,
            "cache_read_input_token_cost_above_272k_tokens": 2e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 4e-07,
            "cache_read_input_token_cost_priority": 2e-07,
            "input_cost_per_token": 2e-06,
            "input_cost_per_token_above_272k_tokens": 4e-06,
            "input_cost_per_token_above_272k_tokens_priority": 8e-06,
            "input_cost_per_token_priority": 4e-06,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "responses",
            "output_cost_per_token": 1e-05,
            "output_cost_per_token_above_272k_tokens": 1.5e-05,
            "output_cost_per_token_above_272k_tokens_priority": 3e-05,
            "output_cost_per_token_priority": 2e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.3-astra": {
            "cache_creation_input_token_cost": 1e-05,
            "cache_creation_input_token_cost_above_12hr": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 4e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_batches": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_priority": 8e-05,
            "cache_creation_input_token_cost_above_12hr_batches": 1e-05,
            "cache_creation_input_token_cost_above_12hr_priority": 4e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 2e-05,
            "cache_creation_input_token_cost_above_272k_tokens_batches": 1e-05,
            "cache_creation_input_token_cost_above_272k_tokens_priority": 4e-05,
            "cache_creation_input_token_cost_batches": 5e-06,
            "cache_creation_input_token_cost_priority": 2e-05,
            "cache_read_input_token_cost": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens": 8e-07,
            "cache_read_input_token_cost_above_272k_tokens_batches": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 1.6e-06,
            "cache_read_input_token_cost_batches": 2e-07,
            "cache_read_input_token_cost_priority": 8e-07,
            "input_cost_per_token": 8e-06,
            "input_cost_per_token_above_272k_tokens": 1.6e-05,
            "input_cost_per_token_above_272k_tokens_batches": 8e-06,
            "input_cost_per_token_above_272k_tokens_priority": 3.2e-05,
            "input_cost_per_token_batches": 4e-06,
            "input_cost_per_token_priority": 1.6e-05,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "chat",
            "output_cost_per_token": 4e-05,
            "output_cost_per_token_above_272k_tokens": 6e-05,
            "output_cost_per_token_above_272k_tokens_batches": 3e-05,
            "output_cost_per_token_above_272k_tokens_priority": 0.00012,
            "output_cost_per_token_batches": 2e-05,
            "output_cost_per_token_priority": 8e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/chat/completions", "/v1/batch", "/v1/responses"],
            "supported_modalities": ["text", "image", "audio"],
            "supported_output_modalities": ["text"],
            "supports_audio_input": True,
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.3-astra-healthcare": {
            "cache_creation_input_token_cost": 1e-05,
            "cache_creation_input_token_cost_above_12hr": 2e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 4e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 2e-05,
            "cache_read_input_token_cost": 4e-07,
            "cache_read_input_token_cost_above_272k_tokens": 8e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 1.6e-06,
            "cache_read_input_token_cost_priority": 8e-07,
            "input_cost_per_token": 8e-06,
            "input_cost_per_token_above_272k_tokens": 1.6e-05,
            "input_cost_per_token_above_272k_tokens_priority": 3.2e-05,
            "input_cost_per_token_priority": 1.6e-05,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "responses",
            "output_cost_per_token": 4e-05,
            "output_cost_per_token_above_272k_tokens": 6e-05,
            "output_cost_per_token_above_272k_tokens_priority": 0.00012,
            "output_cost_per_token_priority": 8e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/responses"],
            "supported_modalities": ["text", "image", "audio"],
            "supported_output_modalities": ["text"],
            "supports_audio_input": True,
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": False,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6.1-terra-healthcare": {
            "cache_creation_input_token_cost": 1.25e-06,
            "cache_creation_input_token_cost_above_12hr": 2.5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 5e-06,
            "cache_creation_input_token_cost_above_272k_tokens": 2.5e-06,
            "cache_read_input_token_cost": 5e-08,
            "cache_read_input_token_cost_above_272k_tokens": 1e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 2e-07,
            "cache_read_input_token_cost_priority": 1e-07,
            "input_cost_per_token": 1e-06,
            "input_cost_per_token_above_272k_tokens": 2e-06,
            "input_cost_per_token_above_272k_tokens_priority": 4e-06,
            "input_cost_per_token_priority": 2e-06,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "responses",
            "output_cost_per_token": 5e-06,
            "output_cost_per_token_above_272k_tokens": 7.5e-06,
            "output_cost_per_token_above_272k_tokens_priority": 1.5e-05,
            "output_cost_per_token_priority": 1e-05,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": True,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        "gpt-6-luna-healthcare": {
            "cache_creation_input_token_cost": 1.25e-07,
            "cache_creation_input_token_cost_above_12hr": 2.5e-07,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 5e-07,
            "cache_creation_input_token_cost_above_272k_tokens": 2.5e-07,
            "cache_read_input_token_cost": 1e-08,
            "cache_read_input_token_cost_above_272k_tokens": 2e-08,
            "cache_read_input_token_cost_above_272k_tokens_priority": 4e-08,
            "cache_read_input_token_cost_priority": 2e-08,
            "input_cost_per_token": 1e-07,
            "input_cost_per_token_above_272k_tokens": 2e-07,
            "input_cost_per_token_above_272k_tokens_priority": 4e-07,
            "input_cost_per_token_priority": 2e-07,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "responses",
            "output_cost_per_token": 5e-07,
            "output_cost_per_token_above_272k_tokens": 7.5e-07,
            "output_cost_per_token_above_272k_tokens_priority": 1.5e-06,
            "output_cost_per_token_priority": 1e-06,
            "reasoning_contexts": ["auto", "current_turn", "all_turns"],
            "reasoning_modes": ["standard", "pro"],
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": True,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },

        "claude-fable-5-2": {
            "cache_creation_input_token_cost": 1e-05,
            "cache_creation_input_token_cost_above_1hr": 1.6e-05,
            "cache_creation_input_token_cost_batches": 5e-06,
            "cache_read_input_token_cost": 2e-07,
            "cache_read_input_token_cost_batches": 1e-07,
            "input_cost_per_token": 8e-06,
            "input_cost_per_token_batches": 4e-06,
            "litellm_provider": 'anthropic',
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
            "mode": 'chat',
            "output_cost_per_token": 4e-05,
            "output_cost_per_token_batches": 2e-05,
            "prompt_cache_min_tokens": 512.0,
            "provider_specific_entry": {"us": 1.1, "fast": 2},
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": 'https://platform.claude.com/docs/en/about-claude/pricing',
            "supports_adaptive_thinking": True,
            "supports_anthropic_compaction": True,
            "supports_assistant_prefill": False,
            "supports_computer_use": True,
            "supports_fast_mode": True,
            "supports_forced_tool_use": False,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_mid_conversation_system": True,
            "supports_native_structured_output": True,
            "supports_output_config": True,
            "supports_pdf_input": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_sampling_params": False,
            "supports_speed": True,
            "supports_tool_choice": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
            "thinking_always_on": True,
        },
        "claude-mythos-5-2": {
            "cache_creation_input_token_cost": 1e-05,
            "cache_creation_input_token_cost_above_1hr": 1.6e-05,
            "cache_creation_input_token_cost_batches": 5e-06,
            "cache_read_input_token_cost": 2e-07,
            "cache_read_input_token_cost_batches": 1e-07,
            "input_cost_per_token": 8e-06,
            "input_cost_per_token_batches": 4e-06,
            "litellm_provider": 'anthropic',
            "max_input_tokens": 1000000,
            "max_output_tokens": 128000,
            "mode": 'chat',
            "output_cost_per_token": 4e-05,
            "output_cost_per_token_batches": 2e-05,
            "prompt_cache_min_tokens": 512.0,
            "provider_specific_entry": {"us": 1.1, "fast": 2},
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": 'https://platform.claude.com/docs/en/about-claude/pricing',
            "supports_adaptive_thinking": True,
            "supports_anthropic_compaction": True,
            "supports_assistant_prefill": False,
            "supports_computer_use": True,
            "supports_fast_mode": True,
            "supports_forced_tool_use": False,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_mid_conversation_system": True,
            "supports_native_structured_output": True,
            "supports_output_config": True,
            "supports_pdf_input": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_sampling_params": False,
            "supports_speed": True,
            "supports_tool_choice": True,
            "supports_vision": True,
            "supports_xhigh_reasoning_effort": True,
            "thinking_always_on": True,
        },
        # gpt-6-cyber — copied from upstream main (5085022, 2026-11-06) and
        # checked against developers.openai.com/api/docs/models/gpt-6-cyber
        # and the pricing page's Cyber table: $20 in / $2 cached / $100 out,
        # cache writes $25 (30-minute) / $50 (12-hour). The long-context
        # columns are "-" and there is no Batch / Flex / Fast row, so none is
        # stored. Long context added 2026-11-12, when the pricing page began
        # listing it (Cyber table, Long view): $40 in / $150 out / $4 cached
        # above 272K. The long-context write columns were "-" then; since
        # 2026-12-08 the Cyber table lists $50 (30-minute) / $100 (12-hour)
        # above 272K, matching the model page.
        # Needs "Daybreak Red access and approval", like
        # gpt-5.6-cyber. OPENAI_SYNTH_DATA overlays the 1,050,000 context
        # window; the model page gives "Maximum input is 922,000".
        "gpt-6-cyber": {
            "cache_creation_input_token_cost": 2.5e-05,
            "cache_creation_input_token_cost_above_12hr": 5e-05,
            "cache_read_input_token_cost": 2e-06,
            "input_cost_per_token": 2e-05,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "chat",
            "output_cost_per_token": 0.0001,
            "input_cost_per_token_above_272k_tokens": 4e-05,
            "output_cost_per_token_above_272k_tokens": 0.00015,
            "cache_read_input_token_cost_above_272k_tokens": 4e-06,
            "cache_creation_input_token_cost_above_272k_tokens": 5e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 0.0001,
            "source": "https://developers.openai.com/api/docs/models/gpt-6-cyber",
            "supported_endpoints": ["/v1/chat/completions", "/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_native_streaming": True,
            "supports_pdf_input": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
        },
        "gpt-image-2.6-sunburst": {
            "cache_read_input_image_token_cost": 2e-06,
            "cache_read_input_token_cost": 1.25e-06,
            "input_cost_per_image_token": 8e-06,
            "input_cost_per_token": 5e-06,
            "litellm_provider": "openai",
            "mode": "image_generation",
            "output_cost_per_image_token": 3e-05,
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/images/generations", "/v1/images/edits"],
            "supports_vision": True,
        },
        "gpt-image-2.6-flare": {
            "cache_read_input_image_token_cost": 2e-06,
            "cache_read_input_token_cost": 1.25e-06,
            "input_cost_per_image_token": 8e-06,
            "input_cost_per_token": 5e-06,
            "litellm_provider": "openai",
            "mode": "image_generation",
            "output_cost_per_image_token": 3e-05,
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/images/generations", "/v1/images/edits"],
            "supports_vision": True,
        },
        # gemini-4-carbon — GA 2026-11-10, copied from upstream main
        # (52d1c4c, 2026-11-12) and checked against aistudio.google.com/docs/
        # pricing: $2.00 in / $10.00 out / $0.10 cache "through November 30,
        # 2026", every tier doubling on 2026-12-01 (Batch / Flex $1 / $5,
        # Priority $3.60 / $18). Same tariff and date as gemini-4-argon, and
        # the same rule: store today's rate, never pre-load the future one.
        # Re-checked on 2026-12-01, when the doubled rate took effect:
        # $4 / $20 / $0.20; Batch / Flex $2 / $10 / $0.10; Priority $7.20 /
        # $36 / $0.36. Implicit caching only; no Free tier.
        "gemini/gemini-4-carbon": {
            "cache_read_input_token_cost": 2e-07,
            "cache_read_input_token_cost_batches": 1e-07,
            "cache_read_input_token_cost_flex": 1e-07,
            "cache_read_input_token_cost_priority": 3.6e-07,
            "google_maps_grounding_cost_per_query": 0.014,
            "input_cost_per_token": 4e-06,
            "input_cost_per_token_batches": 2e-06,
            "input_cost_per_token_flex": 2e-06,
            "input_cost_per_token_priority": 7.2e-06,
            "litellm_provider": 'gemini',
            "max_input_tokens": 1048576,
            "max_output_tokens": 1048576,
            "mode": 'chat',
            "output_cost_per_reasoning_token": 2e-05,
            "output_cost_per_token": 2e-05,
            "output_cost_per_token_batches": 1e-05,
            "output_cost_per_token_flex": 1e-05,
            "output_cost_per_token_priority": 3.6e-05,
            "prompt_cache_min_tokens": 4096.0,
            "rpm": 2000.0,
            "search_context_cost_per_query": {"search_context_size_low": 0.014, "search_context_size_medium": 0.014, "search_context_size_high": 0.014},
            "search_free_requests": {"count": 5000, "period": "month", "shared_group": "gemini-3"},
            "source": 'https://aistudio.google.com/docs/pricing#gemini-4-carbon',
            "supported_endpoints": ["/v1/chat/completions", "/v1/completions"],
            "supported_modalities": ["text", "image", "audio", "video"],
            "supported_output_modalities": ["text"],
            "supports_audio_input": True,
            "supports_audio_output": False,
            "supports_computer_use": True,
            "supports_continuation": True,
            "supports_function_calling": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_url_context": True,
            "supports_video_input": True,
            "supports_vision": True,
            "supports_web_search": True,
            "tpm": 800000.0,
            "web_search_billing_unit": 'per_query',
        },
        # gemini-4-hydrogen — copied from upstream main (32cb45a, 2026-11-13)
        # and checked against ai.google.dev/gemini-api/docs/pricing on
        # 2026-11-13: $1.50 in / $7.50 out (incl. thinking) / $0.075 cache;
        # Batch and Flex $0.75 / $3.75 / $0.0375; Priority $2.70 / $13.50 /
        # $0.135. Unlike Argon and Carbon the page states no end date for
        # this rate. Implicit caching only. Same record shape as Carbon.
        "gemini/gemini-4-hydrogen": {
            "cache_read_input_token_cost": 7.5e-08,
            "cache_read_input_token_cost_batches": 3.75e-08,
            "cache_read_input_token_cost_flex": 3.75e-08,
            "cache_read_input_token_cost_priority": 1.35e-07,
            "google_maps_grounding_cost_per_query": 0.014,
            "input_cost_per_token": 1.5e-06,
            "input_cost_per_token_batches": 7.5e-07,
            "input_cost_per_token_flex": 7.5e-07,
            "input_cost_per_token_priority": 2.7e-06,
            "litellm_provider": 'gemini',
            "max_input_tokens": 1048576,
            "max_output_tokens": 1048576,
            "mode": 'chat',
            "output_cost_per_reasoning_token": 7.5e-06,
            "output_cost_per_token": 7.5e-06,
            "output_cost_per_token_batches": 3.75e-06,
            "output_cost_per_token_flex": 3.75e-06,
            "output_cost_per_token_priority": 1.35e-05,
            "prompt_cache_min_tokens": 4096.0,
            "rpm": 2000.0,
            "search_context_cost_per_query": {"search_context_size_low": 0.014, "search_context_size_medium": 0.014, "search_context_size_high": 0.014},
            "search_free_requests": {"count": 5000, "period": "month", "shared_group": "gemini-3"},
            "source": 'https://aistudio.google.com/docs/pricing#gemini-4-hydrogen',
            "supported_endpoints": ["/v1/chat/completions", "/v1/completions"],
            "supported_modalities": ["text", "image", "audio", "video"],
            "supported_output_modalities": ["text"],
            "supports_audio_input": True,
            "supports_audio_output": False,
            "supports_computer_use": True,
            "supports_continuation": True,
            "supports_function_calling": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_url_context": True,
            "supports_video_input": True,
            "supports_vision": True,
            "supports_web_search": True,
            "tpm": 800000.0,
            "web_search_billing_unit": 'per_query',
        },
        "gpt-6.1-terra": {
            "cache_creation_input_token_cost": 1.25e-06,
            "cache_creation_input_token_cost_above_12hr": 2.5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_batches": 2.5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_flex": 2.5e-06,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_priority": 1e-05,
            "cache_creation_input_token_cost_above_12hr_batches": 1.25e-06,
            "cache_creation_input_token_cost_above_12hr_flex": 1.25e-06,
            "cache_creation_input_token_cost_above_12hr_priority": 5e-06,
            "cache_creation_input_token_cost_above_272k_tokens": 2.5e-06,
            "cache_creation_input_token_cost_above_272k_tokens_batches": 1.25e-06,
            "cache_creation_input_token_cost_above_272k_tokens_flex": 1.25e-06,
            "cache_creation_input_token_cost_above_272k_tokens_priority": 5e-06,
            "cache_creation_input_token_cost_batches": 6.25e-07,
            "cache_creation_input_token_cost_flex": 6.25e-07,
            "cache_creation_input_token_cost_priority": 2.5e-06,
            "cache_read_input_token_cost": 5e-08,
            "cache_read_input_token_cost_above_272k_tokens": 1e-07,
            "cache_read_input_token_cost_above_272k_tokens_batches": 5e-08,
            "cache_read_input_token_cost_above_272k_tokens_flex": 5e-08,
            "cache_read_input_token_cost_above_272k_tokens_priority": 2e-07,
            "cache_read_input_token_cost_batches": 2.5e-08,
            "cache_read_input_token_cost_flex": 2.5e-08,
            "cache_read_input_token_cost_priority": 1e-07,
            "input_cost_per_token": 1e-06,
            "input_cost_per_token_above_272k_tokens": 2e-06,
            "input_cost_per_token_above_272k_tokens_batches": 1e-06,
            "input_cost_per_token_above_272k_tokens_flex": 1e-06,
            "input_cost_per_token_above_272k_tokens_priority": 4e-06,
            "input_cost_per_token_batches": 5e-07,
            "input_cost_per_token_flex": 5e-07,
            "input_cost_per_token_priority": 2e-06,
            "litellm_provider": "openai",
            "max_input_tokens": 922000,
            "max_output_tokens": 128000,
            "mode": "chat",
            "output_cost_per_token": 5e-06,
            "output_cost_per_token_above_272k_tokens": 7.5e-06,
            "output_cost_per_token_above_272k_tokens_batches": 3.75e-06,
            "output_cost_per_token_above_272k_tokens_flex": 3.75e-06,
            "output_cost_per_token_above_272k_tokens_priority": 1.5e-05,
            "output_cost_per_token_batches": 2.5e-06,
            "output_cost_per_token_flex": 2.5e-06,
            "output_cost_per_token_priority": 1e-05,
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
            "search_context_cost_per_query": {"search_context_size_high": 0.01, "search_context_size_low": 0.01, "search_context_size_medium": 0.01},
            "source": "https://developers.openai.com/api/docs/pricing",
            "supported_endpoints": ["/v1/chat/completions", "/v1/batch", "/v1/responses"],
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["text"],
            "supports_computer_use": True,
            "supports_function_calling": True,
            "supports_max_reasoning_effort": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_none_reasoning_effort": True,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_cache_breakpoint": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_tool_search": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
        },
        # gemini-4-neon — GA, copied from upstream main (1d0b0c0, 2026-11-20)
        # and checked against ai.google.dev/gemini-api/docs/pricing on
        # 2026-11-20: $3.00 in / $15.00 out (incl. thinking) / $0.15 cache;
        # Batch and Flex $1.50 / $7.50 / $0.075; Priority $5.40 / $27.00 /
        # $0.27. No prompt-length tiers and no dated price; no Free tier.
        # Implicit caching only. Search and Maps grounding 5,000 free per
        # month (shared with Gemini 3+), then $14 / 1K. Same record shape as
        # gemini-4-hydrogen.
        "gemini/gemini-4-neon": {
            "cache_read_input_token_cost": 1.5e-07,
            "cache_read_input_token_cost_batches": 7.5e-08,
            "cache_read_input_token_cost_flex": 7.5e-08,
            "cache_read_input_token_cost_priority": 2.7e-07,
            "google_maps_grounding_cost_per_query": 0.014,
            "input_cost_per_token": 3e-06,
            "input_cost_per_token_batches": 1.5e-06,
            "input_cost_per_token_flex": 1.5e-06,
            "input_cost_per_token_priority": 5.4e-06,
            "litellm_provider": 'gemini',
            "max_input_tokens": 1048576,
            "max_output_tokens": 1048576,
            "mode": 'chat',
            "output_cost_per_reasoning_token": 1.5e-05,
            "output_cost_per_token": 1.5e-05,
            "output_cost_per_token_batches": 7.5e-06,
            "output_cost_per_token_flex": 7.5e-06,
            "output_cost_per_token_priority": 2.7e-05,
            "prompt_cache_min_tokens": 4096.0,
            "rpm": 2000.0,
            "search_context_cost_per_query": {"search_context_size_low": 0.014, "search_context_size_medium": 0.014, "search_context_size_high": 0.014},
            "search_free_requests": {"count": 5000, "period": "month", "shared_group": "gemini-3"},
            "source": 'https://aistudio.google.com/docs/pricing#gemini-4-neon',
            "supported_endpoints": ["/v1/chat/completions", "/v1/completions"],
            "supported_modalities": ["text", "image", "audio", "video"],
            "supported_output_modalities": ["text"],
            "supports_audio_input": True,
            "supports_audio_output": False,
            "supports_computer_use": True,
            "supports_continuation": True,
            "supports_function_calling": True,
            "supports_minimal_reasoning_effort": False,
            "supports_native_streaming": True,
            "supports_parallel_function_calling": True,
            "supports_pdf_input": True,
            "supports_prompt_caching": True,
            "supports_reasoning": True,
            "supports_response_schema": True,
            "supports_system_messages": True,
            "supports_tool_choice": True,
            "supports_url_context": True,
            "supports_video_input": True,
            "supports_vision": True,
            "supports_web_search": True,
            "supports_xhigh_reasoning_effort": True,
            "tpm": 800000.0,
            "web_search_billing_unit": 'per_query',
        },
        # gemini-nano-banana-3 — successor of gemini-3.1-flash-image, copied
        # from upstream main and checked against the Gemini API pricing page
        # on 2026-12-09: input $1.50 (text/image/video); output $7.50 (text
        # and thinking) / $30.00 (images); Batch $0.75 / $3.75 / $15.00. An
        # image costs 1,120 / 1,680 / 3,780 / 11,340 tokens at 1K / 2K / 4K /
        # 8K, so output_cost_per_image holds the 1K price ($0.0336), as for
        # gemini-nano-banana-2.1. No context caching, Flex or Priority row;
        # no Free tier. Search grounding 5,000 free per month (shared with
        # Gemini 3+), then $14 / 1K. Same record shape as nano-banana-2.1.
        "gemini/gemini-nano-banana-3": {
            "input_cost_per_token": 1.5e-06,
            "input_cost_per_token_batches": 7.5e-07,
            "litellm_provider": 'gemini',
            "max_input_tokens": 131072,
            "max_output_tokens": 65536,
            "mode": 'image_generation',
            "output_cost_per_image": 0.0336,
            "output_cost_per_image_token": 3e-05,
            "output_cost_per_image_token_batches": 1.5e-05,
            "output_cost_per_token": 7.5e-06,
            "output_cost_per_token_batches": 3.75e-06,
            "reasoning_effort_levels": ["none", "minimal", "medium", "high"],
            "rpm": 100.0,
            "search_context_cost_per_query": {"search_context_size_low": 0.014, "search_context_size_medium": 0.014, "search_context_size_high": 0.014},
            "source": 'https://ai.google.dev/gemini-api/docs/pricing#gemini-nano-banana-3',
            "supported_endpoints": ["/v1/chat/completions", "/v1/images/generations", "/v1/images/edits"],
            "supported_modalities": ["text", "image", "video"],
            "supported_output_modalities": ["text", "image"],
            "supports_function_calling": False,
            "supports_logprobs": False,
            "supports_minimal_reasoning_effort": True,
            "supports_pdf_input": True,
            "supports_prompt_caching": False,
            "supports_reasoning": True,
            "supports_response_schema": False,
            "supports_system_messages": True,
            "supports_vision": True,
            "supports_web_search": True,
            "tpm": 500000.0,
            "web_search_billing_unit": 'per_query',
        },
        # gpt-live-1.1 — copied from upstream main (1d0b0c0, 2026-11-20) and
        # checked against developers.openai.com/api/docs/pricing on
        # 2026-11-20: the GPT-Live table lists it next to gpt-live-1 at the
        # same "$0.05 / minute" active rate (billed per second; upstream
        # input_cost_per_second 8.333e-04 x 60 = $0.05). The $0.02 / minute
        # standby rate is not modelled, exactly as for gpt-live-1. No token
        # pricing, so the top-level token prices export as 0.
        "gpt-live-1.1": {
            "input_cost_per_second": 0.000833333333333,
            "litellm_provider": 'openai',
            "mode": 'realtime',
            "source": 'https://developers.openai.com/api/docs/pricing',
            "supported_modalities": ["text", "audio"],
            "supported_output_modalities": ["text", "audio"],
            "supports_audio_input": True,
            "supports_audio_output": True,
            "supports_function_calling": True,
        },
    }

    # ── OpenAI overlays ───────────────────────────────────────────────────
    # Source: developers.openai.com/api/docs/pricing and the per-model pages.
    # Merged on top of upstream via {**existing, **synth}. Every entry below
    # is a field upstream lacks or gets wrong; anything upstream already
    # carries identically has been removed, because a redundant overlay pins
    # stale state the moment the vendor moves (v1.16.18, v1.16.20).
    #
    # Retired 2026-09-30, upstream having caught up exactly:
    #   • gpt-5.4-mini / gpt-5.4-nano short-context max_input and batch
    #     cached-read, gpt-5.5 priority tier, gpt-4o-mini-tts $0.60 text input.
    #   • cache_read_input_image_token_cost on gpt-image-1 / -1-mini / -1.5 /
    #     -2 and on the 2.5 pair. This field started life here as a
    #     PROJECT-INVENTED key (v1.16.28: every OpenAI image SKU publishes a
    #     separate, higher cached-IMAGE rate that cache_read_input_token_cost
    #     cannot hold). Upstream has since adopted the same key with the same
    #     values, so it now flows from there — and is far more likely to be
    #     read by billing code than a local-only field was.
    #   • supports_service_tier on gpt-5 / 5-mini / 5.1 / 5.2 / 5.4 /
    #     5.4-mini / 5.4-nano / 5.5. Upstream never set it, no LiteLLM code
    #     reads it (schema-only), and it was never
    #     vendor-verified per model — a forwarded flag with no effect and no
    #     source. Removed rather than allowlisted.
    OPENAI_SYNTH_DATA: dict[str, dict[str, Any]] = {
        # Data-residency uplift (10%) — absent upstream for these three.
        "gpt-5": {
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
        },
        "gpt-5-mini": {
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
        },
        "gpt-5-nano": {
            "regional_processing_uplift_multiplier_eu": 1.1,
            "regional_processing_uplift_multiplier_us": 1.1,
        },
        # ── Context window ───────────────────────────────────────────────
        # OpenAI publishes BOTH numbers on each model page, and both are
        # correct for different questions:
        #     1,050,000 context window
        #     Maximum input tokens: 922,000   (= 1,050,000 - 128,000 output)
        # Upstream stores 922,000. This catalogue stores the CONTEXT WINDOW in
        # max_input_tokens, which is how the field is used for every other
        # provider here (Claude 1M, Gemini 1,048,576, DeepSeek 1,000,000). The
        # thirteen entries below keep the family internally consistent. Worth
        # revisiting deliberately some day — as one decision across all thirteen.
        #
        # Prices for all thirteen come from upstream unchanged; each was checked
        # against the pricing page when added (short context and >272k, incl.
        # flex / priority / batch). The *_above_272k_tokens_flex overlays that
        # once lived on the gpt-5.6 family were removed on 2026-08-26: kept,
        # they would have billed flex long-context output at $22.50/M against
        # a real $15/M after OpenAI cut the 5.6 Sol tariff.
        "gpt-6-astra": {"max_input_tokens": 1050000},
        "gpt-6.1-sol": {"max_input_tokens": 1050000},  # supersedes gpt-6-sol; cached input halved ($0.10)
        "gpt-6.1-terra": {"max_input_tokens": 1050000},  # pre-staged in PRESTAGED
        "gpt-6.2-astra": {"max_input_tokens": 1050000},  # pre-staged in PRESTAGED
        "gpt-6.2-sol": {"max_input_tokens": 1050000},  # pre-staged in PRESTAGED
        "gpt-6.3-astra": {"max_input_tokens": 1050000},  # pre-staged in PRESTAGED
        "gpt-6-cyber": {"max_input_tokens": 1050000},  # pre-staged in PRESTAGED
        "gpt-6-sol": {"max_input_tokens": 1050000},
        "gpt-6-luna": {"max_input_tokens": 1050000},
        # gpt-6-astra-law: the pricing page's "Legal model configurations"
        # row lists a >272K tier ($20 in / $2.00 cached / $75 out per M,
        # checked 2026-11-18) that the pinned upstream record lacks, so long
        # requests were priced at the short-context rate. Upstream main has
        # the same three values; drop this entry at the next pin bump.
        "gpt-6-astra-law": {
            "cache_read_input_token_cost_above_272k_tokens": 2e-06,
            "input_cost_per_token_above_272k_tokens": 2e-05,
            "output_cost_per_token_above_272k_tokens": 7.5e-05,
        },
        # gpt-6-rosalind — the pricing page's Specialized models table
        # (checked 2026-11-20) lists promotional pricing "at least through
        # December 31, 2026": short context $10 in / $50 out / $1.00 cached,
        # cache writes $12.50 (30-minute) / $25 (12-hour); long context $20 /
        # $75 / $2.00, writes $25 / $50. The pinned upstream record still has
        # the earlier $15 / $75 / $1.50 tariff (every field 1.5x the page), so
        # every Rosalind request was over-billed by 50%. Upstream main fixes
        # only the three short-context fields, so keep the seven long-context
        # and cache-write fields after the next pin bump and drop the rest.
        "gpt-6-rosalind": {
            "cache_creation_input_token_cost": 1.25e-05,
            "cache_creation_input_token_cost_above_12hr": 2.5e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 5e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 2.5e-05,
            "cache_read_input_token_cost": 1e-06,
            "cache_read_input_token_cost_above_272k_tokens": 2e-06,
            "input_cost_per_token": 1e-05,
            "input_cost_per_token_above_272k_tokens": 2e-05,
            "output_cost_per_token": 5e-05,
            "output_cost_per_token_above_272k_tokens": 7.5e-05,
        },
        # gpt-5.6 carries gpt-5.6-sol's tariff field for field. The pricing
        # page (checked 2026-12-02) lists GPT-5.6 Sol at $5 input / $0.50
        # cached / $6.25 30-minute write / $12.50 12-hour write / $30 output
        # per M, and $10 / $1 / $12.50 / $25 / $45 above 272K; Batch and Flex
        # are half of Standard, Fast (formerly Priority) is double. The pinned
        # upstream still has the older $4 / $20 tariff; upstream main already
        # carries these values, so drop the price fields here at the next pin
        # bump. Upstream also lacks the two Batch 12-hour cache-write fields
        # for gpt-5.6 that sol has (2.5x the Batch input); keep those.
        "gpt-5.6": {
            "max_input_tokens": 1050000,
            "cache_creation_input_token_cost": 6.25e-06,
            "cache_creation_input_token_cost_above_12hr": 1.25e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 2.5e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_batches": 1.25e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_flex": 1.25e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_priority": 5e-05,
            "cache_creation_input_token_cost_above_12hr_batches": 6.25e-06,
            "cache_creation_input_token_cost_above_12hr_flex": 6.25e-06,
            "cache_creation_input_token_cost_above_12hr_priority": 2.5e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 1.25e-05,
            "cache_creation_input_token_cost_above_272k_tokens_batches": 6.25e-06,
            "cache_creation_input_token_cost_above_272k_tokens_flex": 6.25e-06,
            "cache_creation_input_token_cost_above_272k_tokens_priority": 2.5e-05,
            "cache_creation_input_token_cost_batches": 3.125e-06,
            "cache_creation_input_token_cost_flex": 3.125e-06,
            "cache_creation_input_token_cost_priority": 1.25e-05,
            "cache_read_input_token_cost": 5e-07,
            "cache_read_input_token_cost_above_272k_tokens": 1e-06,
            "cache_read_input_token_cost_above_272k_tokens_batches": 5e-07,
            "cache_read_input_token_cost_above_272k_tokens_flex": 5e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 2e-06,
            "cache_read_input_token_cost_batches": 2.5e-07,
            "cache_read_input_token_cost_flex": 2.5e-07,
            "cache_read_input_token_cost_priority": 1e-06,
            "input_cost_per_token": 5e-06,
            "input_cost_per_token_above_272k_tokens": 1e-05,
            "input_cost_per_token_above_272k_tokens_batches": 5e-06,
            "input_cost_per_token_above_272k_tokens_flex": 5e-06,
            "input_cost_per_token_above_272k_tokens_priority": 2e-05,
            "input_cost_per_token_batches": 2.5e-06,
            "input_cost_per_token_flex": 2.5e-06,
            "input_cost_per_token_priority": 1e-05,
            "output_cost_per_token": 3e-05,
            "output_cost_per_token_above_272k_tokens": 4.5e-05,
            "output_cost_per_token_above_272k_tokens_batches": 2.25e-05,
            "output_cost_per_token_above_272k_tokens_flex": 2.25e-05,
            "output_cost_per_token_above_272k_tokens_priority": 9e-05,
            "output_cost_per_token_batches": 1.5e-05,
            "output_cost_per_token_flex": 1.5e-05,
            "output_cost_per_token_priority": 6e-05,
        },
        "gpt-5.6-sol": {
            "max_input_tokens": 1050000,
            "cache_creation_input_token_cost": 6.25e-06,
            "cache_creation_input_token_cost_above_12hr": 1.25e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 2.5e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_batches": 1.25e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_flex": 1.25e-05,
            "cache_creation_input_token_cost_above_12hr_above_272k_tokens_priority": 5e-05,
            "cache_creation_input_token_cost_above_12hr_batches": 6.25e-06,
            "cache_creation_input_token_cost_above_12hr_flex": 6.25e-06,
            "cache_creation_input_token_cost_above_12hr_priority": 2.5e-05,
            "cache_creation_input_token_cost_above_272k_tokens": 1.25e-05,
            "cache_creation_input_token_cost_above_272k_tokens_batches": 6.25e-06,
            "cache_creation_input_token_cost_above_272k_tokens_flex": 6.25e-06,
            "cache_creation_input_token_cost_above_272k_tokens_priority": 2.5e-05,
            "cache_creation_input_token_cost_batches": 3.125e-06,
            "cache_creation_input_token_cost_flex": 3.125e-06,
            "cache_creation_input_token_cost_priority": 1.25e-05,
            "cache_read_input_token_cost": 5e-07,
            "cache_read_input_token_cost_above_272k_tokens": 1e-06,
            "cache_read_input_token_cost_above_272k_tokens_batches": 5e-07,
            "cache_read_input_token_cost_above_272k_tokens_flex": 5e-07,
            "cache_read_input_token_cost_above_272k_tokens_priority": 2e-06,
            "cache_read_input_token_cost_batches": 2.5e-07,
            "cache_read_input_token_cost_flex": 2.5e-07,
            "cache_read_input_token_cost_priority": 1e-06,
            "input_cost_per_token": 5e-06,
            "input_cost_per_token_above_272k_tokens": 1e-05,
            "input_cost_per_token_above_272k_tokens_batches": 5e-06,
            "input_cost_per_token_above_272k_tokens_flex": 5e-06,
            "input_cost_per_token_above_272k_tokens_priority": 2e-05,
            "input_cost_per_token_batches": 2.5e-06,
            "input_cost_per_token_flex": 2.5e-06,
            "input_cost_per_token_priority": 1e-05,
            "output_cost_per_token": 3e-05,
            "output_cost_per_token_above_272k_tokens": 4.5e-05,
            "output_cost_per_token_above_272k_tokens_batches": 2.25e-05,
            "output_cost_per_token_above_272k_tokens_flex": 2.25e-05,
            "output_cost_per_token_above_272k_tokens_priority": 9e-05,
            "output_cost_per_token_batches": 1.5e-05,
            "output_cost_per_token_flex": 1.5e-05,
            "output_cost_per_token_priority": 6e-05,
        },
        "gpt-5.6-terra": {"max_input_tokens": 1050000},
        "gpt-5.6-luna": {"max_input_tokens": 1050000},
        # Standalone TTS — billed per CHARACTER, a field upstream lacks.
        # Source openai.com: tts-1 $15 / 1M characters, tts-1-hd $30.
        "tts-1": {
            "output_cost_per_character": 1.5e-05,
            "supported_modalities": ["text"],
            "supported_output_modalities": ["audio"],
        },
        "tts-1-hd": {
            "output_cost_per_character": 3e-05,
            "supported_modalities": ["text"],
            "supported_output_modalities": ["audio"],
        },
        # GPT Image 2.5 — there is NO bare `gpt-image-2.5`; OpenAI ships the
        # generation as two named variants (sunburst: editing precision;
        # flare: speed). Identical tariff, which the model pages state
        # outright: "Token rates match GPT Image 2." Upstream now carries both
        # with every price; only the modality metadata it lacks is added.
        #
        # Batch image output (pricing page, Batch tier, 2026-11-03): $15 for
        # GPT Image 2 / 2.5, $16 for 1.5, $4 for 1-mini; upstream lacks it.
        # Batch cached image input ($1, 1-mini $0.13) has no upstream field
        # name, so it is not stored and bills at the standard cached rate.
        "gpt-image-2.5-sunburst": {
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["image"],
            "supports_pdf_input": False,  # CAPABILITY_OVERRIDES: "text, image" only
            "output_cost_per_image_token_batches": 1.5e-05,
        },
        "gpt-image-2.5-flare": {
            "supported_modalities": ["text", "image"],
            "supported_output_modalities": ["image"],
            "supports_pdf_input": False,  # CAPABILITY_OVERRIDES: "text, image" only
            "output_cost_per_image_token_batches": 1.5e-05,
        },
        # Upstream marks gpt-image-2 PDF-capable; its model page says "Input
        # modalities: text, image". See _SRC_GPT_IMAGE_NO_PDF.
        "gpt-image-2": {"supports_pdf_input": False, "output_cost_per_image_token_batches": 1.5e-05},
        # GPT Image 2.6 (pre-staged in PRESTAGED): "Input modalities: text,
        # image". Upstream sets supports_pdf_input=true, as it did for 2.5.
        # Absent at the pin, so no allowlist entry yet; add both pairs to
        # CAPABILITY_OVERRIDES (_SRC_GPT_IMAGE_NO_PDF) when the pin brings
        # them in.
        **dict.fromkeys(
            ("gpt-image-2.6-sunburst", "gpt-image-2.6-flare"),
            {
                "supported_modalities": ["text", "image"],
                "supported_output_modalities": ["image"],
                "supports_pdf_input": False,
            },
        ),
        # gpt-4o-mini-tts: the pricing page lists only text input $0.60 and
        # audio output $12 per M. Upstream adds a $10 output_cost_per_token
        # that OpenAI does not publish. Every output token of this model is
        # audio, so the generic output rate is pinned to the audio one and an
        # output count without the audio breakdown still bills at $12.
        "gpt-4o-mini-tts": {"output_cost_per_token": 1.2e-05},
        # Web search: "$10.00 / 1k calls" for the current tool on all models.
        # Upstream stores $25 / 1k, the rate of "Web search preview
        # (non-reasoning models)". Not modelled: on gpt-4o-mini and
        # gpt-4.1-mini the current tool also bills "a fixed block of 8,000
        # input tokens per call".
        **dict.fromkeys(
            ("gpt-4.1", "gpt-4.1-mini", "gpt-4o-mini"),
            {
                "search_context_cost_per_query": {
                    "search_context_size_low": 0.01,
                    "search_context_size_medium": 0.01,
                    "search_context_size_high": 0.01,
                },
            },
        ),
    }

    # Supported model modes
    SUPPORTED_MODES = [
        "chat",
        "embedding",
        "image_generation",
        "video_generation",
        "audio_speech",
        "audio_transcription",
        "responses",
        # LiteLLM re-classified the /v1/realtime SKUs from mode "chat" to a
        # dedicated "realtime" mode (observed 2026-08-21). Without this entry
        # the curated realtime allow-list (gpt-realtime,
        # gpt-4o-realtime-preview-2024-12-17 — see INCLUDE_PATTERNS) silently
        # drops out of the export as unsupported_mode.
        "realtime",
        # Decision models (TypeSafe Jev): no generated text, only typed
        # answers — probabilities, a choice, or a score.
        "evaluation",
    ]

    # Mode to model type mapping
    MODE_MAPPING = {
        "chat": "language",
        "completion": "language",
        "embedding": "embedding",
        "image_generation": "image",
        "video_generation": "video",
        "audio_transcription": "audio",
        "audio_speech": "audio",
        # OpenAI's /v1/responses endpoint (codex family, gpt-*-pro, deep-research)
        # is still an LLM interaction. Downstream schema treats it as language.
        "responses": "language",
        # /v1/realtime is a bidirectional speech+text session — an LLM
        # interaction, same reasoning as "responses" above. Mapping to
        # "language" also preserves the downstream contract: these SKUs
        # exported as type "language" while upstream still called them "chat".
        "realtime": "language",
        # A new type, by decision (2026-10-13): decision models are not
        # language models to the user, so they get their own type. Consumers
        # must accept "decision" before this export reaches them.
        "evaluation": "decision",
    }

    # Provider-specific exclusion rules
    PROVIDER_EXCLUSION_RULES: dict[str, dict[str, Any]] = {
        "openai": {
            # Exclude legacy GPT-4 (gpt-4, gpt-4-turbo, gpt-4-32k, gpt-4-YYYY-MM-DD)
            # but *keep* the GPT-4o family (gpt-4o, gpt-4o-mini, gpt-4o-realtime-*,
            # gpt-4o-mini-transcribe, gpt-4o-mini-tts, etc.) — filtered per-SKU
            # via INCLUDE_PATTERNS + global excludes.
            # Exclude o1 series (keep o3, o4 series).
            # Exclude gpt-*-chat without -latest suffix (keep gpt-*-chat-latest).
            # Exclude ada embedding models (keep text-embedding-*-large/small only).
            # Exclude search-api models.
            # Image: keep gpt-image-* only; exclude dall-e-* and chatgpt-image-*.
            "patterns": [
                # Exclude legacy GPT-4 (gpt-4, gpt-4-turbo, gpt-4-32k,
                # gpt-4-YYYY-MM-DD) — but keep the "4o" family (gpt-4o, gpt-4o-*)
                # AND the "4.x" lineage (gpt-4.1{,-mini,-nano}). Both are filtered
                # downstream via INCLUDE_PATTERNS + global excludes / date_pattern.
                re.compile(r"^gpt-4(?:$|-turbo|-32k|-\d)", re.IGNORECASE),
                re.compile(r"^o1", re.IGNORECASE),
                re.compile(r"^gpt-.*-chat$", re.IGNORECASE),
                re.compile(r"^text-embedding-ada", re.IGNORECASE),
                re.compile(r"-search-api$", re.IGNORECASE),
                re.compile(r"^dall-e", re.IGNORECASE),
                re.compile(r"^chatgpt-image", re.IGNORECASE),
            ],
            "custom_check": None,
            "description": "Exclude legacy gpt-4 (not 4o family), o1, gpt-*-chat w/o -latest, ada, search-api, dall-e, chatgpt-image",
        },
        "anthropic": {
            # Only allow models starting with 'claude-'
            # Exclude Claude 4.1 versions
            "patterns": [re.compile(r"claude-\w+-4-1$", re.IGNORECASE)],
            "custom_check": lambda key: not key.startswith("claude-"),
            "description": "Only allow claude-* prefix, exclude regional variants and Claude 4.1",
        },
        "google": {
            # Exclude gemini versions below 2.5 (keep 2.5, 3.x, and above)
            # Image: exclude imagen-* and experimental flash-exp-image models
            "patterns": [
                re.compile(r"^gemini/gemini-1\.", re.IGNORECASE),
                re.compile(r"^gemini/gemini-2\.[0-4]", re.IGNORECASE),
                re.compile(r"^gemini/imagen", re.IGNORECASE),
                re.compile(r"flash-exp-image", re.IGNORECASE),
            ],
            "custom_check": None,
            "description": "Exclude gemini <2.5, imagen-*, flash-exp-image",
        },
        "gemini": {
            # Same as google - for when litellm_provider is 'gemini' instead of 'google'
            "patterns": [
                re.compile(r"^gemini/gemini-1\.", re.IGNORECASE),
                re.compile(r"^gemini/gemini-2\.[0-4]", re.IGNORECASE),
                re.compile(r"^gemini/imagen", re.IGNORECASE),
                re.compile(r"flash-exp-image", re.IGNORECASE),
            ],
            "custom_check": None,
            "description": "Exclude gemini <2.5, imagen-*, flash-exp-image",
        },
        "zai": {
            # Reverse-whitelist: only ZAI_ALLOWED_KEYS pass through.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.ZAI_ALLOWED_KEYS,
            "description": "Allow only whitelisted zai/glm-* keys (see ZAI_ALLOWED_KEYS)",
        },
        "bigmodel": {
            # Reverse-whitelist: only BIGMODEL_ALLOWED_KEYS pass through.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.BIGMODEL_ALLOWED_KEYS,
            "description": "Allow only whitelisted bigmodel/glm-* keys (see BIGMODEL_ALLOWED_KEYS)",
        },
        "deepseek": {
            # Reverse-whitelist: only DEEPSEEK_ALLOWED_KEYS pass through.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.DEEPSEEK_ALLOWED_KEYS,
            "description": "Allow only whitelisted deepseek/* keys (see DEEPSEEK_ALLOWED_KEYS)",
        },
        "typesafe": {
            # Reverse-whitelist: only TYPESAFE_ALLOWED_KEYS pass through.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.TYPESAFE_ALLOWED_KEYS,
            "description": "Allow only whitelisted typesafe/* keys (see TYPESAFE_ALLOWED_KEYS)",
        },
        "moonshot": {
            # Reverse-whitelist: only MOONSHOT_ALLOWED_KEYS pass through.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.MOONSHOT_ALLOWED_KEYS,
            "description": "Allow only whitelisted moonshot/* keys (see MOONSHOT_ALLOWED_KEYS)",
        },
        "dashscope": {
            # Reverse-whitelist: only DASHSCOPE_ALLOWED_KEYS pass through.
            # Upstream carries 45 dashscope/* keys (qwen, plus third-party
            # models resold through Model Studio); everything outside the
            # whitelist stays filtered out.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.DASHSCOPE_ALLOWED_KEYS,
            "description": "Allow only whitelisted dashscope/* keys (see DASHSCOPE_ALLOWED_KEYS)",
        },
        "volcengine": {
            # Reverse-whitelist: only VOLCENGINE_ALLOWED_KEYS pass through.
            # Today this is Seedance 2.0 video models; chat/embedding SKUs
            # carried by upstream under the same provider stay filtered out.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.VOLCENGINE_ALLOWED_KEYS,
            "description": "Allow only whitelisted volcengine/doubao-seedance-* keys (see VOLCENGINE_ALLOWED_KEYS)",
        },
        "byteplus": {
            # Reverse-whitelist: only BYTEPLUS_ALLOWED_KEYS pass through.
            # Overseas (BytePlus ModelArk) Dreamina Seedance video SKUs;
            # any other byteplus/* key upstream may carry stays filtered out.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.BYTEPLUS_ALLOWED_KEYS,
            "description": "Allow only whitelisted byteplus/* Seedance and Seedream keys (see BYTEPLUS_ALLOWED_KEYS)",
        },
        "new-api": {
            # Reverse-whitelist: only NEWAPI_ALLOWED_KEYS pass through.
            # new-api mirrors third-party SKUs on a separate provider
            # namespace; see NEWAPI_MIRROR_SOURCES for the source mapping.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.NEWAPI_ALLOWED_KEYS,
            "description": "Allow only whitelisted new-api/* keys (see NEWAPI_ALLOWED_KEYS)",
        },
        "ecloud_aicc": {
            # Reverse-whitelist: only ECLOUD_AICC_ALLOWED_KEYS pass through.
            # Same mirror-provider mechanism as new-api; see
            # ECLOUD_AICC_MIRROR_SOURCES for the source mapping.
            "patterns": [],
            "custom_check": lambda key: key.lower() not in ModelSyncRules.ECLOUD_AICC_ALLOWED_KEYS,
            "description": "Allow only whitelisted ecloud_aicc/* keys (see ECLOUD_AICC_ALLOWED_KEYS)",
        },
    }

    # Global exclude patterns
    EXCLUDE_PATTERNS = [
        re.compile(r"^openai/"),  # Exclude models with openai/ prefix
        re.compile(r"^ft:"),  # Exclude fine-tuned models
        re.compile(r"-latest$"),  # Exclude models ending with -latest
        re.compile(r"/latest$"),  # Exclude models ending with /latest
        re.compile(r"-preview$"),  # Exclude models ending with -preview
        re.compile(r"-preview-"),  # Exclude models containing -preview-
        re.compile(r"^latest$"),  # Exclude models named exactly 'latest'
        re.compile(r"-old$"),  # Exclude old versions
        re.compile(r"-deprecated$"),  # Exclude deprecated models
        re.compile(r"-legacy$"),  # Exclude legacy models
        re.compile(r"^azure/.*"),  # Exclude Azure specific models
        re.compile(r"^sagemaker/.*"),  # Exclude Sagemaker models
        re.compile(r"^bedrock/.*"),  # Exclude Bedrock models
        re.compile(r"^palm/.*"),  # Exclude PaLM models (deprecated)
        re.compile(r"^gemini/gemini-.*-\d{3}$"),  # Exclude Gemini versioned models
        re.compile(r"^gpt-realtime", re.IGNORECASE),  # Exclude gpt-realtime-* models
        re.compile(r"^gpt-audio", re.IGNORECASE),  # Exclude gpt-audio-* models
        # Image generation size/quality variants (e.g. low/1024-x-1024/gpt-image-1.5)
        re.compile(r"^(low|medium|high|standard|hd|auto)/", re.IGNORECASE),
        re.compile(r"^\d+-x-\d+/", re.IGNORECASE),
    ]

    # Exclude specific model keys (exact match)
    EXCLUDE_MODEL_KEYS = [
        # OpenAI legacy/older models
        "gpt-3.5-turbo",
        "gpt-3.5-turbo-16k",
        "gpt-4",
        "gpt-4-32k",
        "gpt-4-turbo",
        # OpenAI audio-transcription scope WIDENED to full-fat ASR 2026-09-04.
        # gpt-4o-transcribe, gpt-transcribe and gpt-live-transcribe used to
        # sit here on a "mini SKU only" product scope, with a note saying to
        # promote them if the scope ever widened. It has — they are now in
        # the INCLUDE_PATTERNS allow-list alongside the realtime SKUs.
        #
        # gpt-4o-transcribe-diarize stays out by decision (2026-11-06). It is
        # now on the pricing page's Transcription table ($2.50 / $10,
        # ~$0.006/min), so the old "no authoritative rate" reason no longer
        # holds; it shuts down 2027-02-26 with gpt-4o-transcribe.
        "gpt-4o-transcribe-diarize",
        # SHUT DOWN by OpenAI — retired from the export 2026-09-14. Calls to
        # these fail; they are not merely superseded. Verified against
        # developers.openai.com/api/docs/deprecations, whose tables are
        # labelled "Shutdown date" and whose own definition is explicit: "At
        # the time of the shut down, the model or endpoint will no longer be
        # accessible."
        #
        #   key                   shutdown       replacement
        #   gpt-5-chat-latest     2026-07-23     gpt-5.6-sol
        #   gpt-5.1-chat-latest   2026-07-23     gpt-5.6-sol
        #   gpt-5.2-chat-latest   2026-08-10     gpt-5.6-sol
        #   gpt-5.3-chat-latest   2026-08-10     gpt-5.6-sol
        #
        # That is EVERY *-chat-latest SKU the catalogue carried. They reached
        # the export through the ^gpt-.*-chat-latest$ INCLUDE_PATTERN, which
        # admits the family wholesale and has no notion of lifecycle. The
        # pattern is kept so a future chat-latest is still picked up, which
        # also means it will be admitted with no decision made — check the
        # deprecations page when one appears.
        "gpt-5-chat-latest",
        "gpt-5.1-chat-latest",
        "gpt-5.2-chat-latest",
        "gpt-5.3-chat-latest",
        # Second batch, retired from the export 2026-10-26. Same page,
        # "2026-04-22: Legacy GPT model snapshots": "Access to these models
        # was shut down on October 23, 2026."
        #
        #   key            shutdown      replacement
        #   gpt-4.1-nano   2026-10-23    gpt-5.6-luna
        #   gpt-image-1    2026-10-23    gpt-image-2.5-sunburst / -flare
        #   o3-mini        2026-10-23    gpt-5.6-sol
        #   o4-mini        2026-10-23    gpt-5.6-terra
        #
        # Exact keys on purpose: gpt-image-1-mini is NOT in that batch (its
        # shutdown is 2026-12-01) and must not be caught by a prefix.
        "gpt-4.1-nano",
        "gpt-image-1",
        "o3-mini",
        "o4-mini",
        # Third batch, retired from the export 2026-12-02. Same page, "Past
        # deprecations": shutdown date Dec 1, 2026, notice date Jun 2, 2026.
        #
        #   key               shutdown      replacement
        #   gpt-image-1-mini  2026-12-01    gpt-image-2.6-sunburst / -flare
        #   gpt-image-1.5     2026-12-01    gpt-image-2.6-sunburst / -flare
        "gpt-image-1-mini",
        "gpt-image-1.5",
        # OpenAI responses-mode variants outside the approved whitelist.
        # (gpt-5.3-codex is the sanctioned responses SKU; the wider codex /
        # pro / deep-research families are intentionally kept out — same
        # narrow-scope policy as audio.)
        "gpt-5-codex",
        "gpt-5-pro",
        "gpt-5.1-codex",
        "gpt-5.1-codex-max",
        "gpt-5.1-codex-mini",
        "gpt-5.2-codex",
        "gpt-5.2-pro",
        "gpt-5.4-pro",
        "gpt-5.5-pro",
        "o3-deep-research",
        "o3-pro",
        "o4-mini-deep-research",
        # Same policy, a 2026-09 arrival. Not on the official pricing page and
        # no model page on developers.openai.com — it entered the export on
        # its own the first time upstream published it, the THIRD time this
        # has happened (gpt-live-1 in v1.16.30, then this). OpenAI has no
        # reverse-whitelist, so its
        # scope is enforced only by exclusion patterns that new keys can
        # simply fail to match.
        #
        #   gpt-5.5-cyber — superseded Daybreak cyber model. The pricing
        #     page's "Cyber models" table lists only gpt-5.6-sol and
        #     gpt-5.6-cyber, and the deprecations page already retires
        #     gpt-5.4-cyber (2026-10-01) in favour of gpt-5.6-cyber. Its
        #     upstream prices are identical to gpt-5.6-cyber's short-context
        #     tier, but it lacks the >272k tier that entry carries.
        #
        # Promote it if it appears on the official pricing page.
        # (gpt-rosalind-research was excluded here too until 2026-10-10, when
        # it and gpt-rosalind-discovery appeared in the pricing page's
        # Specialized models table at $5 / $0.50 / $25.)
        "gpt-5.5-cyber",
        # Note: gpt-audio-* and gpt-realtime-* are excluded via EXCLUDE_PATTERNS
        # Anthropic: RETIRED on Anthropic-operated platforms 2026-11-30,
        # retired from the export 2026-12-02. platform.claude.com/docs/en/
        # about-claude/model-deprecations lists claude-sonnet-4-5-20250929 as
        # "Retired" (deprecated 2026-09-30, retired 2026-11-30; replacement
        # claude-sonnet-5-5), and the retirement "includes claude-sonnet-4-5,
        # the same model's ID without a date". "Requests to retired models
        # fail." Only Bedrock still serves it, which this catalogue excludes.
        "claude-sonnet-4-5",
        "claude-sonnet-4-5-20250929",
        # Gemini non-standard models
        "gemini/gemini-gemma-2-27b-it",
        "gemini/gemini-gemma-2-9b-it",
        "gemini/gemini-pro",
        "gemini/gemini-pro-vision",
        # Gemini special-purpose models
        "gemini/gemini-3.1-pro-preview-customtools",
        "gemini/gemini-3.1-flash-live-preview",
        # SHUT DOWN by Google — retired from the export 2026-09-14. These are
        # not "old but usable"; calls to them fail. Verified against
        # ai.google.dev/gemini-api/docs/deprecations plus the models page,
        # which labels the first two "(Shut down)" and has dropped the last
        # two entirely. Every replacement is already in the catalogue, so
        # nothing is left uncovered.
        #
        #   key                             shutdown      replacement
        #   gemini-3-pro-preview            2026-03-09    gemini-3.1-pro-preview
        #   gemini-3.1-flash-lite-preview   2026-05-25    gemini-3.1-flash-lite
        #   gemini-3-pro-image-preview      2026-06-25    gemini-3-pro-image
        #   gemini-3.1-flash-image-preview  2026-06-25    gemini-3.1-flash-image
        #
        # They reached the export through the ^gemini/gemini-[3-9].*-preview$
        # INCLUDE_PATTERN, which admits 3.x previews wholesale and has no
        # notion of lifecycle. Nothing in the pipeline reads a shutdown date,
        # so a retired model stays in the catalogue until someone checks the
        # deprecations page by hand. That is the actual gap here.
        "gemini/gemini-3-pro-preview",
        "gemini/gemini-3.1-flash-lite-preview",
        "gemini/gemini-3-pro-image-preview",
        "gemini/gemini-3.1-flash-image-preview",
        # Same policy, 2026-08 arrivals: non-conversational Gemini modalities.
        # The Google scope is Gemini 2.5+ chat (Flash / Flash-Lite / Pro),
        # Gemini Embedding, and the gemini-*-image* series — audio is not in
        # it. These two reach the filter only because the
        # ^gemini/gemini-[3-9].*-preview$ INCLUDE_PATTERN (written to admit
        # 3.x *chat* previews) is broader than its intent, so excluding them
        # is a scope decision, not a data problem. Mirrors the narrow-scope
        # policy applied to OpenAI audio above. Remove an entry here if the
        # product scope widens to Gemini speech.
        "gemini/gemini-3.1-flash-tts-preview",
        "gemini/gemini-3.5-live-translate-preview",
        # Same scope rule, 2026-09 arrivals. These carry no "-preview" suffix,
        # so unlike the two above nothing else keeps them out — without these
        # entries they enter the export on the next regeneration.
        #
        # Speech-to-text, i.e. the audio modality the Google scope excludes
        # (Gemini 2.5+ chat + Gemini Embedding + gemini-*-image*).
        "gemini/gemini-3.5-transcribe",
        "gemini/gemini-3.5-transcribe-live",
        # Same scope rule, 2026-09 arrivals: the Gemini Live API pair. Both
        # are mode "realtime" with audio in and out — the modality the Google
        # scope excludes — and they join gemini-3.1-flash-live-preview and
        # gemini-3.5-live-translate-preview, already excluded on the same
        # basis. Like the transcribe pair they carry no "-preview" suffix, so
        # nothing else keeps them out.
        #
        # Listed in BOTH forms: upstream publishes a bare key alongside the
        # gemini/ one for these, and both reach the filter.
        "gemini/gemini-3.8-live",
        "gemini/gemini-3.8-live-extended-thinking",
        # Same scope rule, 2026-09 arrivals: the Gemini 3.8 TTS pair, both
        # mode "audio_speech". They join gemini-3.1-flash-tts-preview and
        # gemini-2.5-flash-preview-tts, already excluded on the same basis.
        # Like the transcribe and live pairs before them they carry no
        # "-preview" suffix, so nothing else keeps them out.
        "gemini/gemini-3.8-flash-tts",
        "gemini/gemini-3.8-flash-lite-tts",
        "gemini-3.8-live",
        "gemini-3.8-live-extended-thinking",
        # Same scope rule, 2026-12 arrivals on live upstream: the Gemini 4 Live
        # API pair, both mode "realtime" with audio in and out. The pricing
        # page lists them as Live API models (audio priced per token and per
        # minute). Excluded before the next pin bump brings them in: they
        # carry no "-preview" suffix, so nothing else keeps them out.
        "gemini/gemini-4-live",
        "gemini/gemini-4-live-translate",
        # Same scope rule, 2026-12 arrivals on live upstream: Gemini Transcribe
        # 1 and Transcribe Live 1 (GA 2026-12-10), mode "audio_transcription",
        # the drop-in successors of the gemini-3.5-transcribe pair excluded
        # above. Speech-to-text is outside the Google scope, and the keys carry
        # no "-preview" suffix, so nothing else keeps them out of the next pin
        # bump.
        "gemini/gemini-transcribe-1",
        "gemini/gemini-transcribe-live-1",
        # DEFERRED, not rejected: ai.google.dev calls gemini-omni-1.1-flash
        # "our next-generation video generation and editing model", but
        # upstream classifies it as mode "chat" and carries only the $1.50 in
        # / $9.00 out text rates. The published tariff also has a SECOND
        # output tier — $17.50 per M for video output (5,792 tokens per
        # second of 720p, ~$0.10/s) — which that shape cannot express, so
        # importing it as chat would under-bill video output by roughly half.
        # Admit it once the mode and the video output tier are modelled.
        "gemini/gemini-omni-1.1-flash",
        # Deferred for the same reason: gemini-omni-1.2-flash (GA, the 1.1
        # successor; 1.1 routes to it from 2026-12-03). Upstream main now
        # carries the video output tier ($12.00 per M video tokens, matching
        # the pricing page) but still as mode "chat" on /v1beta/interactions.
        # Listed so it cannot enter on the next pin bump without a decision.
        "gemini/gemini-omni-1.2-flash",
        # Same scope rule, 2026-11 arrival: Genie 4 (GA 2026-11-19), an
        # interactive world-generation model that streams 720p / 24 fps video
        # with audio from text, a reference image and controls. Upstream
        # carries it as mode "chat" on /v1beta/interactions with an
        # output_cost_per_video_token ($17.50 per M) that the catalogue does
        # not model — the same shape as the Omni pair above. Video generation
        # is outside the Google scope, and the bare key carries no "-preview"
        # suffix, so nothing else keeps it out of the next pin bump.
        "gemini/genie-4",
    ]

    # Date patterns for validation
    DATE_PATTERNS = {
        "yyyymmdd_dash": re.compile(r"-(\d{4})-(\d{2})-(\d{2})$"),
        "yyyymmdd": re.compile(r"(\d{4})(\d{2})(\d{2})$"),
        "mmdd": re.compile(r"-(\d{2})(\d{2})$"),
    }

    # Claude dated snapshot pattern: claude-{variant}-{major}-{minor}-{YYYYMMDD}
    # Example: claude-sonnet-4-5-20250929, claude-opus-4-7-20260416
    CLAUDE_DATED_PATTERN = re.compile(
        r"^claude-([a-z]+)-(\d+)-(\d+)-(\d{4})(\d{2})(\d{2})$",
        re.IGNORECASE,
    )

    # Minimum claude version allowed for dated snapshots
    CLAUDE_DATED_MIN_VERSION = (4, 5)

    # Core claude variants that follow the "Claude {ver} {Variant}" naming
    # pattern (e.g. Claude 4.5 Sonnet, Claude 5 Sonnet). Non-core variants
    # (fable, mythos, ...) keep their fallback capitalized form.
    _CORE_CLAUDE_VARIANTS = frozenset({"opus", "sonnet", "haiku"})

    # Include patterns (exceptions to exclude rules)
    # NOTE: INCLUDE_PATTERNS shortcuts date_pattern and EXCLUDE_PATTERNS only.
    # It does NOT override PROVIDER_EXCLUSION_RULES or EXCLUDE_MODEL_KEYS —
    # both are checked BEFORE the include patterns in
    # should_exclude_with_reason, so an exact-match exclusion always wins.
    # (This note used to claim EXCLUDE_MODEL_KEYS was shortcut too; it never
    # was. Corrected 2026-09-14 after checking the actual evaluation order.)
    # Provider-level exclusions must still be narrowed at their own site.
    INCLUDE_PATTERNS: list[re.Pattern] = [
        re.compile(r"^gpt-.*-chat-latest$", re.IGNORECASE),  # Allow gpt-*-chat-latest despite -latest rule
        # The current ChatGPT model is published as plain `chat-latest` (no
        # gpt- prefix), so the pattern above misses it. It is listed in the
        # Specialized table of developers.openai.com/api/docs/pricing
        # (checked 2026-11-13: $5.00 in / $30.00 out / $0.50 cached) and is
        # not on the deprecations page. Exact match only.
        re.compile(r"^chat-latest$"),
        re.compile(r"^gemini/gemini-[3-9].*-preview$", re.IGNORECASE),  # Allow Gemini 3.x+ preview models
        # TypeSafe's jev-latest / jev-preview are documented aliases, not
        # stale snapshots; TYPESAFE_ALLOWED_KEYS alone decides scope.
        re.compile(r"^typesafe/", re.IGNORECASE),
        # OpenAI audio / realtime allow-list (exact match). Needed to
        # bypass -preview- / date_pattern / ^gpt-realtime global excludes
        # on the dated realtime preview and the gpt-realtime-* keys.
        #
        # Scope = the "Realtime and audio generation models" and
        # "Transcription models" tables of developers.openai.com/api/docs/pricing
        # (snapshot 2026-09-04), plus the older SKUs below that are no longer
        # on the pricing page but still have live model pages.
        # Volcengine Seedream version stamps. contains_date_pattern() fires on
        # the 8-digit YYYYMMDD form (doubao-seedream-4-0-20260415) but not on
        # the 6-digit YYMMDD one, so without this the catalogue would carry an
        # arbitrary subset of the dated Seedream SKUs. Which keys are admitted
        # is decided by VOLCENGINE_ALLOWED_KEYS, checked earlier; this only
        # stops the generic date rule from second-guessing that decision.
        re.compile(r"^volcengine/doubao-seedream-", re.IGNORECASE),
        re.compile(r"^gpt-4o$", re.IGNORECASE),
        re.compile(r"^gpt-4o-mini$", re.IGNORECASE),
        # Current realtime generation. gpt-realtime-2 / -1.5 / -mini are
        # deliberately NOT here: they are superseded by 2.1. The pricing page
        # lists 2 and 1.5 again (checked 2026-11-06) and -mini shuts down
        # 2027-01-20; keeping 2 and 1.5 out is a decision, not a missing rate.
        # gpt-audio-1.5 stays behind "^gpt-audio" by the same decision.
        re.compile(r"^gpt-realtime-2\.1$", re.IGNORECASE),
        re.compile(r"^gpt-realtime-2\.1-mini$", re.IGNORECASE),
        re.compile(r"^gpt-realtime-translate$", re.IGNORECASE),
        re.compile(r"^gpt-realtime-whisper$", re.IGNORECASE),
        # gpt-live-1 — full-duplex voice, $0.05/minute billed per second
        # (upstream input_cost_per_second 8.333e-04 x 60 = $0.05). It has NO
        # token pricing at all, so its top-level input/output_cost_per_token
        # export as 0; the real rate is input_cost_per_second in raw_data.
        #
        # Listed here for the record, not because it is load-bearing: nothing
        # excludes it. "^gpt-realtime" and "^gpt-audio" do not match
        # "gpt-live-1", so it entered the export on its own the first time
        # upstream published it. That is worth knowing — the OpenAI audio
        # "allow-list" is a set of exceptions to EXCLUDE_PATTERNS, not a
        # whitelist, so any future OpenAI key that dodges those patterns is
        # admitted automatically rather than by decision.
        re.compile(r"^gpt-live-1$", re.IGNORECASE),
        # Previous realtime generation — off the pricing page but the model
        # pages are still live, so they stay until OpenAI retires them.
        # gpt-realtime itself is now scheduled: shutdown 2027-01-20,
        # replacement gpt-realtime-2.1 (already carried).
        re.compile(r"^gpt-realtime$", re.IGNORECASE),
        # gpt-4o-realtime-preview-2024-12-17 had an include line here. REMOVED
        # 2026-09-14: OpenAI shut the whole gpt-4o-realtime-preview family
        # down on 2026-05-07 (replacement gpt-realtime-1.5, itself superseded
        # by gpt-realtime-2.1, which we carry). With the include gone the
        # generic "-preview-" and date-pattern rules exclude it again, so no
        # EXCLUDE_MODEL_KEYS entry is needed — the model only ever reached
        # the export because this line let it past them.
        re.compile(r"^gpt-4o-mini-transcribe$", re.IGNORECASE),
        re.compile(r"^gpt-4o-mini-tts$", re.IGNORECASE),
        re.compile(r"^whisper-1$", re.IGNORECASE),
        re.compile(r"^tts-1$", re.IGNORECASE),
        re.compile(r"^tts-1-hd$", re.IGNORECASE),
    ]

    # Live upstream (moving target). Used for the export's `source` metadata
    # and by drift_report.py's default, which asks "what would change if we
    # synced today?".
    DATA_SOURCE_URL = (
        "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json"
    )

    # Pinned upstream snapshot — the input filtered_models.json is generated
    # from. A raw URL at a commit SHA is immutable, so regeneration is
    # reproducible: `python filter_models.py` against this snapshot must
    # reproduce the committed export exactly, and CI enforces that.
    #
    # Bumping the pin IS the upstream sync. Change the SHA, regenerate, and
    # review `python drift_report.py --pinned` before committing — every
    # capability and price change the bump brings in lands in one reviewed
    # diff instead of leaking into unrelated PRs.
    UPSTREAM_PIN = "fcef9cd0a3aa69580a87293f724d8afb11de8858"  # BerriAI/litellm main, 2026-11-03
    UPSTREAM_SNAPSHOT_URL = (
        "https://raw.githubusercontent.com/BerriAI/litellm/"
        f"{UPSTREAM_PIN}/model_prices_and_context_window.json"
    )

    # Sync configuration
    SYNC_CONFIG = {
        "max_retries": 3,
        "retry_delay": 5000,
        "timeout": 30000,
        "batch_size": 50,
        "price_change_threshold": 0.0001,
    }

    @classmethod
    def is_valid_date_pattern(cls, year: int, month: int, day: int) -> bool:
        """Check if a string is a valid date in the expected range."""
        if year < 2020 or year > 2030:
            return False
        if month < 1 or month > 12:
            return False
        if day < 1 or day > 31:
            return False
        return True

    @classmethod
    def is_claude_dated_snapshot(cls, model_key: str) -> bool:
        """
        Check if model_key is a claude dated snapshot with version >= CLAUDE_DATED_MIN_VERSION.

        Matches: claude-{variant}-{major}-{minor}-{YYYYMMDD}
        Allows only versions >= 4.5 (configurable via CLAUDE_DATED_MIN_VERSION).
        Rejects 3.x snapshots and 4.0/4.1 snapshots.
        """
        match = cls.CLAUDE_DATED_PATTERN.match(model_key)
        if not match:
            return False

        year = int(match.group(4))
        month = int(match.group(5))
        day = int(match.group(6))
        if not cls.is_valid_date_pattern(year, month, day):
            return False

        major = int(match.group(2))
        minor = int(match.group(3))
        return (major, minor) >= cls.CLAUDE_DATED_MIN_VERSION

    @classmethod
    def contains_date_pattern(cls, model_key: str) -> bool:
        """Check if a model key contains a date pattern."""
        # Check YYYY-MM-DD pattern
        dash_match = cls.DATE_PATTERNS["yyyymmdd_dash"].search(model_key)
        if dash_match:
            year, month, day = int(dash_match.group(1)), int(dash_match.group(2)), int(dash_match.group(3))
            if cls.is_valid_date_pattern(year, month, day):
                return True

        # Check YYYYMMDD pattern
        yyyymmdd_match = cls.DATE_PATTERNS["yyyymmdd"].search(model_key)
        if yyyymmdd_match:
            year, month, day = int(yyyymmdd_match.group(1)), int(yyyymmdd_match.group(2)), int(yyyymmdd_match.group(3))
            if cls.is_valid_date_pattern(year, month, day):
                return True

        # Check MMDD pattern
        mmdd_match = cls.DATE_PATTERNS["mmdd"].search(model_key)
        if mmdd_match:
            month, day = int(mmdd_match.group(1)), int(mmdd_match.group(2))
            if 1 <= month <= 12 and 1 <= day <= 31:
                return True

        return False

    @classmethod
    def should_exclude_by_provider(cls, model_key: str, provider: str) -> bool:
        """Check if a model key should be excluded based on provider-specific rules."""
        rules = cls.PROVIDER_EXCLUSION_RULES.get(provider.lower())
        if not rules:
            return False

        # Check patterns
        patterns = rules.get("patterns", [])
        for pattern in patterns:
            if pattern.search(model_key):
                return True

        # Check custom function
        custom_check = rules.get("custom_check")
        if custom_check and callable(custom_check):
            return custom_check(model_key)

        return False

    @classmethod
    def should_exclude_with_reason(
        cls, model_key: str, provider: str | None = None
    ) -> tuple[bool, str | None]:
        """
        Check exclusion and return the rule that triggered it.

        Returns:
            (True, reason) if excluded, where reason is one of:
                'provider_exclusion', 'exact_match', 'date_pattern', 'global_exclusion'
            (False, None) if not excluded
        """
        # ArticuLM keys are allowlisted ahead of every other rule: their
        # route provider's reverse whitelist would otherwise drop them. This
        # also bypasses EXCLUDE_MODEL_KEYS, so retiring an ArticuLM key means
        # deleting it from ARTICULM_ALLOWED_KEYS and ARTICULM_SYNTH_DATA.
        if model_key in cls.ARTICULM_ALLOWED_KEYS:
            return False, None

        # Provider-specific exclusion rules have highest priority
        if provider and cls.should_exclude_by_provider(model_key, provider):
            return True, "provider_exclusion"

        # Check exact match exclude list
        if model_key in cls.EXCLUDE_MODEL_KEYS:
            return True, "exact_match"

        # Check include patterns (exceptions to global rules)
        for pattern in cls.INCLUDE_PATTERNS:
            if pattern.search(model_key):
                return False, None

        # Allow claude dated snapshots with version >= CLAUDE_DATED_MIN_VERSION
        if cls.is_claude_dated_snapshot(model_key):
            return False, None

        # Check for date patterns
        if cls.contains_date_pattern(model_key):
            return True, "date_pattern"

        # Check global exclude patterns
        for pattern in cls.EXCLUDE_PATTERNS:
            if pattern.search(model_key):
                return True, "global_exclusion"

        return False, None

    @classmethod
    def should_exclude(cls, model_key: str, provider: str | None = None) -> bool:
        """Check if a model key should be excluded."""
        excluded, _ = cls.should_exclude_with_reason(model_key, provider)
        return excluded

    # Per-mode pricing fields used for "non-zero price" validation
    PRICE_FIELDS_BY_MODE = {
        # Image generation. OUTPUT fields are listed too, and they matter:
        # a model billed purely on generated images with free input — e.g.
        # volcengine/doubao-seedream-5-0-flash, whose input is 免费 — has no
        # non-zero input field at all and was invisible to this check before
        # 2026-09-17. Third instance of the same defect class, after
        # tiered_pricing (v1.16.19) and realtime input_cost_per_second
        # (v1.16.26): a priced model vanishing because the vendor bills on
        # an axis this tuple did not enumerate.
        "image_generation": (
            "input_cost_per_token",
            "input_cost_per_image_token",
            "input_cost_per_image",
            "output_cost_per_token",
            "output_cost_per_image_token",
            "output_cost_per_image",
        ),
        # Volcengine Seedance: USD/token via the standard
        # output_cost_per_token family, tiered by resolution (base 720p
        # / 1080p / 4K) and v2v marker. Any one non-zero tier is
        # sufficient to consider the SKU priced. CNY-source values are
        # converted at the policy FX rate (_CNY_USD_FX_RATE) before they
        # get here.
        "video_generation": (
            "output_cost_per_token",
            "output_cost_per_token_with_input_video",
            "output_cost_per_token_1080p",
            "output_cost_per_token_1080p_with_input_video",
            "output_cost_per_token_4k",
            "output_cost_per_token_4k_with_input_video",
        ),
        # Audio speech (TTS): billed on text input + audio output. Different
        # families bill differently — gpt-4o-*-tts uses per-token + per-audio-
        # token; tts-1 / tts-1-hd bill per character. Any one non-zero field
        # means priced.
        "audio_speech": (
            "input_cost_per_token",
            "output_cost_per_token",
            "output_cost_per_audio_token",
            "output_cost_per_second",
            "input_cost_per_character",
            "output_cost_per_character",
        ),
        # Audio transcription (ASR): billed on audio input. whisper-1 uses
        # per-second, gpt-4o-*-transcribe uses per-token + per-audio-token
        # (with a text output cost too). Any one non-zero field means priced.
        "audio_transcription": (
            "input_cost_per_second",
            "input_cost_per_audio_token",
            "input_cost_per_token",
        ),
        # Realtime (/v1/realtime): a bidirectional session billed on four
        # axes — text in/out plus audio in/out — and some SKUs add
        # input_cost_per_image for vision turns. Any one non-zero field
        # means priced, same tolerance as the audio modes.
        #
        # input_cost_per_second is here because not every realtime SKU is
        # token-billed: gpt-realtime-translate is quoted purely per minute
        # ($0.034/min → input_cost_per_second upstream) and carries no token
        # price at all, so without this field it reads as unpriced and gets
        # dropped. Same class of bug as should_exclude_due_to_price not
        # reading tiered_pricing — a priced model silently vanishing because
        # the vendor bills it on an axis this table did not list.
        "realtime": (
            "input_cost_per_token",
            "output_cost_per_token",
            "input_cost_per_audio_token",
            "output_cost_per_audio_token",
            "input_cost_per_image",
            "input_cost_per_second",
        ),
    }

    @staticmethod
    def _has_tiered_price(model_data: dict[str, Any]) -> bool:
        """True if ``tiered_pricing`` carries at least one non-zero input price.

        Shape (LiteLLM upstream):
            "tiered_pricing": [
                {"range": [0, 256000], "input_cost_per_token": 4e-07,
                 "output_cost_per_token": 1.6e-06},
                ...
            ]
        """
        tiers = model_data.get("tiered_pricing")
        if not isinstance(tiers, list):
            return False
        for tier in tiers:
            if not isinstance(tier, dict):
                continue
            value = tier.get("input_cost_per_token")
            if value is not None and value > 0:
                return True
        return False

    @classmethod
    def should_exclude_due_to_price(cls, model_data: dict[str, Any]) -> bool:
        """Check if a model should be excluded due to zero/missing price."""
        mode = model_data.get("mode")

        # Image generation: accept any non-zero input pricing field
        # (some models bill per token, others per image)
        if mode == "image_generation":
            for field in cls.PRICE_FIELDS_BY_MODE["image_generation"]:
                value = model_data.get(field)
                if value is not None and value > 0:
                    return False
            return True

        # Video generation: provider-specific keyed pricing (Volcengine
        # uses volcengine_video_output_cost_per_million_tokens_*); a SKU
        # is considered priced if any one resolution-tier field is set.
        if mode == "video_generation":
            for field in cls.PRICE_FIELDS_BY_MODE["video_generation"]:
                value = model_data.get(field)
                if value is not None and value > 0:
                    return False
            return True

        # Audio speech / transcription / realtime: schema-heterogeneous
        # (per-second vs per-token vs per-audio-token). Any one non-zero
        # field is enough.
        if mode in ("audio_speech", "audio_transcription", "realtime"):
            for field in cls.PRICE_FIELDS_BY_MODE.get(mode, ()):
                value = model_data.get(field)
                if value is not None and value > 0:
                    return False
            return True

        input_cost = model_data.get("input_cost_per_token")
        output_cost = model_data.get("output_cost_per_token")

        # Tiered pricing (阶梯计价): some vendors — Alibaba's Qwen family in
        # particular — bill at a unit price that depends on the total input
        # size of the request, and LiteLLM upstream expresses that as a
        # `tiered_pricing` array INSTEAD of the flat cost fields. Such a SKU
        # is priced even though input_cost_per_token is absent, so treat a
        # tier array carrying any non-zero input price as priced.
        #
        # This repo still populates the flat fields for the SKUs it curates
        # (see the note in DASHSCOPE_SYNTH_DATA on which tier is used and
        # why); the branch exists so an upstream-only tiered entry is not
        # silently dropped as "zero price" the way dashscope/qwen-flash was.
        if cls._has_tiered_price(model_data):
            return False

        if input_cost is None or input_cost == 0:
            return True

        # Input-only billing: embeddings, and decision models (TypeSafe Jev:
        # "Output tokens are free"), so a zero output price is correct there.
        if mode not in ("embedding", "evaluation"):
            if output_cost is None or output_cost == 0:
                return True

        return False

    @classmethod
    def is_provider_supported(cls, provider: str | None) -> bool:
        """Check if a provider is supported."""
        if provider is None:
            return False
        return provider.lower() in cls.PROVIDERS

    @classmethod
    def is_mode_supported(cls, mode: str | None) -> bool:
        """Check if mode is supported (only 'chat' mode)."""
        if mode is None:
            return False
        return mode in cls.SUPPORTED_MODES

    @classmethod
    def map_provider_name(cls, provider: str | None) -> str:
        """Map provider name to standardized name."""
        if provider is None:
            return ""
        normalized = provider.lower()
        return cls.PROVIDER_MAPPING.get(normalized, normalized)

    @classmethod
    def map_mode_to_type(cls, mode: str | None) -> str:
        """Map mode to model type."""
        if mode is None:
            return "language"
        return cls.MODE_MAPPING.get(mode, "language")

    @classmethod
    def format_model_name(cls, model_key: str, provider: str) -> str:
        """
        Format model key to friendly display name.

        Examples:
            claude-opus-4-1 → Claude Opus 4.1
            gpt-5-mini → GPT-5 Mini
            o3-mini → o3 Mini
            gemini-2.5-flash → Gemini 2.5 Flash
        """
        key = model_key.lower()

        # ArticuLM: explicit names (ARTICULM_DISPLAY_NAMES).
        if key in cls.ARTICULM_DISPLAY_NAMES:
            return cls.ARTICULM_DISPLAY_NAMES[key]

        # Anthropic: claude-opus-4-1 → Claude Opus 4.1
        # Official naming (Claude 4.x / 5 generation) is variant-first:
        # "Claude Opus 4.7", "Claude Sonnet 5", "Claude Haiku 4.5"
        # — matching platform.claude.com. (Claude 3 used version-first,
        # e.g. "Claude 3.5 Sonnet"; Anthropic switched the order at Claude 4.)
        if provider == "anthropic" or key.startswith("claude-"):
            # Dated snapshot: claude-sonnet-4-5-20250929 → Claude Sonnet 4.5
            # Official display names carry NO date suffix — a dated snapshot
            # shares its base model's display name (platform.claude.com); the
            # date lives only in model_key, which still disambiguates the entry.
            dated = cls.CLAUDE_DATED_PATTERN.match(key)
            if dated:
                variant = dated.group(1).capitalize()
                major_version = dated.group(2)
                minor_version = dated.group(3)
                return f"Claude {variant} {major_version}.{minor_version}"

            parts = key.replace("claude-", "").split("-")
            # Expected format: opus-4-1, sonnet-4-5, haiku-4-5
            if len(parts) >= 3:
                variant = parts[0].capitalize()  # Opus, Sonnet, Haiku
                major_version = parts[1]  # 4
                minor_version = parts[2]  # 1, 5
                return f"Claude {variant} {major_version}.{minor_version}"
            # Major-only for core variants, e.g. claude-sonnet-5 → "Claude Sonnet 5".
            # Restricted to the standard Opus/Sonnet/Haiku family so that
            # non-core variants (fable, mythos, ...) keep their fallback form.
            if len(parts) == 2 and parts[0] in cls._CORE_CLAUDE_VARIANTS:
                variant = parts[0].capitalize()
                major_version = parts[1]
                return f"Claude {variant} {major_version}"
            # Fallback: capitalize words (e.g. claude-fable-5 → "Claude Fable 5")
            return " ".join(w.capitalize() for w in key.split("-"))

        # OpenAI — each family per OpenAI's own house style (openai.com):
        #   gpt-5-mini → GPT-5 mini, gpt-5.4-nano → GPT-5.4 nano (mini/nano
        #   lowercase); o3-mini → o3-mini, o4-mini → o4-mini (lowercase and
        #   hyphenated, shown as the id); text-embedding-3-large kept as the
        #   lowercase id; gpt-5.3-codex → GPT-5.3-Codex (hyphenated Codex);
        #   gpt-4o-realtime-preview-<date> → GPT-4o Realtime (drop the snapshot).
        if provider == "openai":
            # Embedding and standalone TTS models are presented as their
            # lowercase id (openai.com utility-model style): text-embedding-3-*,
            # tts-1, tts-1-hd.
            if key.startswith(("text-embedding-", "tts-")):
                return key

            # Image: gpt-image-1 → GPT Image 1, gpt-image-1.5 → GPT Image 1.5
            if key.startswith("gpt-image-"):
                suffix = key.replace("gpt-image-", "")
                suffix_formatted = " ".join(w.capitalize() for w in suffix.split("-"))
                return f"GPT Image {suffix_formatted}"

            # o series: shown exactly as the lowercase id — o3, o3-mini, o4-mini.
            if re.match(r"^o\d+", key):
                return key

            # GPT series: gpt-5-mini → GPT-5 mini
            if key.startswith("gpt-"):
                # Dated realtime preview: gpt-4o-realtime-preview-2024-12-17
                # → GPT-4o Realtime (drop the -preview-<date> snapshot tail).
                gpt_key = re.sub(r"-preview-\d{4}-\d{2}-\d{2}$", "", key)
                parts = gpt_key.replace("gpt-", "").split("-")
                head = parts[0]
                # Codex is hyphenated in OpenAI's naming (GPT-5.3-Codex).
                if parts[1:] == ["codex"]:
                    return f"GPT-{head.upper()}-Codex"
                # str.title() mangles branded abbreviations (Tts → TTS) and would
                # uppercase the size suffixes; patch both so mini / nano stay
                # lowercase per OpenAI's house style.
                overrides = {"tts": "TTS", "asr": "ASR", "mini": "mini", "nano": "nano"}
                fmt = lambda w: overrides.get(w.lower(), w.capitalize())
                # Non-numeric head (e.g. gpt-realtime, gpt-audio) → "GPT Realtime"
                # (space, no dash — OpenAI's brand style for named products).
                if not re.match(r"^\d", head):
                    return "GPT " + " ".join(fmt(w) for w in parts)
                # Numeric head with the branded "4o" lowercase-o family:
                # keep the "o" lowercase per OpenAI's official spelling
                # (GPT-4o, GPT-4o Mini). Guarded by a strict \d+o$ match so
                # generic versions (5, 5.5, 4.1) still uppercase normally.
                if re.match(r"^\d+o$", head, re.IGNORECASE):
                    version = head.lower()
                else:
                    version = head.upper()
                suffix = " ".join(fmt(w) for w in parts[1:])
                return f"GPT-{version} {suffix}" if suffix else f"GPT-{version}"

            # Fallback
            return " ".join(w.capitalize() for w in key.split("-"))

        # GLM family (zai / bigmodel):
        #   zai/glm-4.7 → GLM-4.7, zai/glm-4.5-air → GLM-4.5-Air,
        #   zai/glm-4.5v → GLM-4.5V, zai/glm-4-32b-0414-128k → GLM-4-32B-0414-128K,
        #   bigmodel/glm-4.7 → GLM-4.7 (same rule, region differs via `provider`).
        if provider in ("zai", "bigmodel") or key.startswith(("zai/", "bigmodel/")):
            suffix = re.sub(r"^(zai|bigmodel)/(glm-)?", "", key, flags=re.IGNORECASE)
            overrides = cls.ZAI_NAME_SEGMENT_OVERRIDES
            # str.title() uppercases each letter-run head, naturally producing
            # 32B / 128K / 4.5V; overrides patch branded suffixes (FlashX, AirX, OCR).
            name = "-".join(overrides.get(p.lower(), p.title()) for p in suffix.split("-"))
            # Only glm-* keys are GLM models; bigmodel/embedding-3 is
            # "Embedding-3" in Zhipu's own docs, not "GLM-Embedding-3".
            is_glm = re.match(r"^(zai|bigmodel)/glm-", key, re.IGNORECASE)
            return "GLM-" + name if is_glm else name

        # Volcengine / new-api / ecloud_aicc Doubao families:
        #   volcengine/doubao-seedance-2-0-260128       → Doubao-Seedance 2.0
        #   volcengine/doubao-seedance-2-0-fast-260128  → Doubao-Seedance 2.0 Fast
        #   volcengine/doubao-seedance-2-0-mini-260615  → Doubao-Seedance 2.0 Mini
        #   volcengine/doubao-seedance-2-0              → Doubao-Seedance 2.0
        #   volcengine/doubao-seedream-5-0-pro-260628   → Doubao-Seedream 5.0 Pro
        #   volcengine/doubao-seedream-5-0-flash        → Doubao-Seedream 5.0 Flash
        #   new-api/doubao-seedance-2-0-fast            → Doubao-Seedance 2.0 Fast
        #   ecloud_aicc/doubao-seedance-2-0-mini        → Doubao-Seedance 2.0 Mini
        # Dated suffixes (-260128, -260615) are the official Volcengine
        # model-version stamps (YYMMDD); strip them for the friendly name.
        # new-api and ecloud_aicc are catalogue-layer mirror providers that
        # reuse Volcengine's naming; the branch covers all three prefixes.
        #
        # The family (seedance video / seedream image) is CAPTURED rather
        # than hard-coded. It used to be literal "Doubao-Seedance" with a
        # regex that only stripped the seedance prefix, so the first
        # non-Seedance volcengine SKU rendered as
        # "Doubao-Seedance volcengine/doubao.seedream 5 0 Pro" — the prefix
        # survived the failed substitution and was then split on "-".
        # The match is now a guard: a key that fits neither family falls
        # through to the generic formatter instead of producing that.
        seedx = re.match(
            r"^(?:volcengine|new-api|ecloud_aicc)/doubao-(seedance|seedream)-(.+)$",
            key,
            flags=re.IGNORECASE,
        )
        if seedx and (
            provider in ("volcengine", "new-api", "ecloud_aicc")
            or key.startswith(("volcengine/", "new-api/", "ecloud_aicc/"))
        ):
            family = seedx.group(1).capitalize()
            # Drop the trailing version stamp. Volcengine uses YYMMDD for most
            # SKUs but shipped at least one 8-digit YYYYMMDD
            # (doubao-seedream-4-0-20260415), so both widths are handled.
            suffix = re.sub(r"-(?:\d{8}|\d{6})$", "", seedx.group(2))
            parts = suffix.split("-")
            version = (
                f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else suffix
            )
            variant = (
                " ".join(p.capitalize() for p in parts[2:])
                if len(parts) > 2
                else ""
            )
            return f"Doubao-{family} {version} {variant}".rstrip()

        # BytePlus (overseas Ark) Dreamina Seedance video:
        #   byteplus/dreamina-seedance-2-5-260628       → Dreamina Seedance 2.5
        #   byteplus/dreamina-seedance-2-0-fast-260128  → Dreamina Seedance 2.0 Fast
        #   byteplus/dreamina-seedance-2-0-mini         → Dreamina Seedance 2.0 Mini
        # Same YYMMDD-stripping shape as the Volcengine branch above, but the
        # brand renders as "Dreamina Seedance" with a SPACE — that is how
        # docs.byteplus.com writes it, whereas Volcengine writes the
        # hyphenated "Doubao-Seedance". Per-vendor official naming, as of
        # v1.16.2; do not "normalise" the two to match each other.
        #
        # BytePlus Seedream images follow the ID's own brand prefix, as
        # docs.byteplus.com does ("Dola Seedream 5.0 Pro"):
        #   byteplus/dola-seedream-5-0-pro-260628  → Dola Seedream 5.0 Pro
        #   byteplus/seedream-4-5-251128           → Seedream 4.5
        # A byteplus key matching neither family falls through to the generic
        # formatter, the same guard as the Volcengine branch above.
        bp = re.match(
            r"^byteplus/(dreamina-seedance|dola-seedream|seedream)-(.+)$",
            key,
            flags=re.IGNORECASE,
        )
        if bp and (provider == "byteplus" or key.startswith("byteplus/")):
            brand = " ".join(p.capitalize() for p in bp.group(1).split("-"))
            suffix = re.sub(r"-\d{6}$", "", bp.group(2))  # drop -YYMMDD
            parts = suffix.split("-")
            version = f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else suffix
            variant = (
                " ".join(p.capitalize() for p in parts[2:])
                if len(parts) > 2
                else ""
            )
            return f"{brand} {version} {variant}".rstrip()

        # DashScope (Alibaba Model Studio):
        #   dashscope/qwen3.8-flash → Qwen3.8-Flash
        #   dashscope/decision-model → Decision Model (non-Qwen: spaces)
        # Alibaba writes model IDs lowercase in the API but renders the brand
        # as "Qwen3.8-Flash" in prose and in the vision docs' capability
        # tables; hyphenated title-case matches how this catalogue already
        # renders GLM-5.3-Flash and DeepSeek-V4-Flash.
        if provider == "dashscope" or key.startswith("dashscope/"):
            suffix = re.sub(r"^dashscope/", "", key, flags=re.IGNORECASE)
            # Parameter-count segments are upper-cased the way Alibaba writes
            # them: qwen3.8-2.4t-a95b → Qwen3.8-2.4T-A95B, not "2.4t-A95b".
            # Matches a size token — optional letter, digits/dot, unit letter
            # (2.4t, a95b, 30b) — and leaves ordinary words to capitalize().
            def _seg(part: str) -> str:
                if re.fullmatch(r"[a-z]?[\d.]+[a-z]", part, flags=re.IGNORECASE):
                    return part.upper()
                return part.capitalize()

            if not suffix.startswith("qwen"):
                # Alibaba's non-Qwen models are named in plain words:
                # decision-model → "Decision Model" (qwencloud model card).
                return " ".join(_seg(p) for p in suffix.split("-"))
            return "-".join(_seg(p) for p in suffix.split("-"))

        # DeepSeek:
        #   deepseek/deepseek-v4-flash → DeepSeek-V4-Flash
        #   deepseek/deepseek-v4-pro   → DeepSeek-V4-Pro
        # Branded camel-case (DeepSeek) deliberately differs from str.title().
        if provider == "deepseek" or key.startswith("deepseek/"):
            suffix = re.sub(r"^deepseek/(deepseek-)?", "", key, flags=re.IGNORECASE)
            # str.title() naturally produces V4 / R1 etc. — no overrides needed today.
            return "DeepSeek-" + "-".join(p.title() for p in suffix.split("-"))

        # Moonshot (Kimi): moonshot/kimi-k3 → Kimi K3,
        #   moonshot/kimi-k2.7-code → Kimi K2.7 Code. Space-separated per
        #   Kimi's official brand; version tokens (k3, k2.7) upcase.
        if provider == "moonshot" or key.startswith("moonshot/"):
            suffix = re.sub(r"^moonshot/(kimi-)?", "", key, flags=re.IGNORECASE)
            # Branded segment casing (Kimi's official spelling).
            overrides = {"highspeed": "HighSpeed"}
            parts = []
            for p in suffix.split("-"):
                if p.lower() in overrides:
                    parts.append(overrides[p.lower()])
                elif re.match(r"^k\d", p, re.IGNORECASE):  # version token: k3, k2.7
                    parts.append(p.upper())
                else:
                    parts.append(p.capitalize())
            return "Kimi " + " ".join(parts)

        # Decision 3.0 under typesafe/: typesafe/articulm-d3-mini →
        #   Articulm D3 Mini. Checked before the Jev rule, which would
        #   otherwise name it "Jev Articulm-d3-mini".
        m = re.fullmatch(r"typesafe/articulm-d3-(\w+)", key, flags=re.IGNORECASE)
        if m:
            return "Articulm D3 " + m.group(1).capitalize()

        # TypeSafe: typesafe/jev-1.13.0 → Jev 1.13 (the docs' own name; a
        #   zero patch is dropped), typesafe/jev-latest → Jev Latest.
        if provider == "typesafe" or key.startswith("typesafe/"):
            suffix = re.sub(r"^typesafe/(jev-)?", "", key, flags=re.IGNORECASE)
            return "Jev " + (re.sub(r"\.0$", "", suffix) if suffix[:1].isdigit() else suffix.capitalize())

        # Google: gemini-2.5-flash → Gemini 2.5 Flash
        # gemini/gemini-2.5-flash → Gemini 2.5 Flash
        if provider == "google" or key.startswith("gemini"):
            # Remove gemini/ prefix if present
            clean_key = key
            if clean_key.startswith("gemini/"):
                clean_key = clean_key[7:]  # Remove 'gemini/'
            # Remove gemini- prefix
            clean_key = clean_key.replace("gemini-", "")

            # Embedding models: gemini-embedding-2 → Gemini Embedding 2
            # ("Embedding" capitalized, per Google's "Gemini Embedding" brand).
            if clean_key.startswith("embedding"):
                rest = clean_key[len("embedding"):].lstrip("-")
                return f"Gemini Embedding {rest}".rstrip()

            parts = clean_key.split("-")
            # Named families lead with a word, not a version number:
            # gemini-nano-banana-2.1 → Gemini Nano Banana 2.1 (Google's own
            # spelling). Treating "nano" as the version slot rendered it
            # lowercase and uncapitalized.
            if parts and not parts[0][:1].isdigit():
                return "Gemini " + " ".join(w.capitalize() for w in parts)
            if len(parts) >= 2:
                version = parts[0]  # 2.5, 1.5
                variant = " ".join(w.capitalize() for w in parts[1:])  # Flash, Flash Lite, Pro
                # Flash-Lite is hyphenated in Google's official naming.
                variant = variant.replace("Flash Lite", "Flash-Lite")
                return f"Gemini {version} {variant}"
            return " ".join(w.capitalize() for w in clean_key.split("-"))

        # Fallback: capitalize each word
        return " ".join(w.capitalize() for w in key.split("-"))

    @classmethod
    def is_default_available(cls, model_key: str, provider: str, model_type: str = "language") -> bool:
        """
        Check if a model is default available for users.

        Rules:
        - Default: true for all models
        - Image models (model_type == "image"): false
        - OpenAI o series (o3, o4, etc.): false
        - OpenAI chat series (gpt-*-chat-*): false

        Args:
            model_key: Model identifier
            provider: Provider name (mapped, lowercase)
            model_type: Mapped model type (language, embedding, image, audio)

        Returns:
            True if model is default available, False otherwise
        """
        # Image / video models require special access by default
        if model_type in ("image", "video"):
            return False

        # Default is true
        is_available = True

        # OpenAI specific rules
        if provider == "openai":
            # o series: o3, o3-mini, o4, o4-mini, etc.
            if re.match(r"^o\d", model_key.lower()):
                is_available = False
            # chat series: gpt-*-chat-*
            elif re.search(r"-chat-", model_key.lower()):
                is_available = False

        return is_available

    # Vision detection for GLM-family vision SKUs (zai/ and bigmodel/).
    # LiteLLM source often omits supports_vision; we infer it from the key.
    _GLM_VISION_KEY = re.compile(
        r"^(?:zai|bigmodel)/glm-(?:[\d.]+v(?:-|$)|ocr$|ocr-)", re.IGNORECASE
    )

    @classmethod
    def resolve_supports_vision(
        cls, model_key: str, provider: str, raw_value: bool
    ) -> bool:
        """Return supports_vision, inferring True for GLM vision SKUs when upstream omits it."""
        if raw_value:
            return True
        if provider in ("zai", "bigmodel") and cls._GLM_VISION_KEY.match(model_key):
            return True
        return False

    # ── Model family (reporting dimension) ────────────────────────────────
    # Closed set: the brand a model belongs to, independent of who hosts it.
    # Consumers group reports by it; an unknown value is a consumer-side
    # "other". New values only by PR, together with the snapshot test in
    # tests/. "articulm" means models offered under the ArticuLM name, i.e.
    # ArticuLM's own builds (today Decision 3.0, whose served weights may be
    # derivatives of the open-weight release). A third-party brand that
    # ArticuLM merely hosts keeps its own family (a self-hosted DeepSeek is
    # "deepseek"). "seed" covers the Seedance / Seedream media models only;
    # ByteDance's Seed LLMs would need their own pattern.
    MODEL_FAMILIES = frozenset({
        "openai", "anthropic", "google", "glm", "deepseek", "kimi", "qwen",
        "seed", "typesafe", "articulm", "minimax",
    })

    # Providers that only ever carry one family get a default.
    _SINGLE_FAMILY_PROVIDERS: dict[str, str] = {
        "openai": "openai",
        "anthropic": "anthropic",
        "google": "google",
        "zai": "glm",
        "bigmodel": "glm",
        "deepseek": "deepseek",
        "moonshot": "kimi",
    }

    # Multi-family hosts (and any key that must override its provider's
    # default) match on the full key. A key on a multi-family host that
    # matches nothing resolves to None, and the export test fails: there is
    # deliberately no fallback, so a newly whitelisted third-party model on
    # Volcengine or DashScope cannot be silently filed under the host's brand.
    _MODEL_FAMILY_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
        (re.compile(r"^typesafe/jev-"), "typesafe"),
        (re.compile(r"^typesafe/articulm-d3-"), "articulm"),
        (re.compile(r"^articulm/articulm-minimax-"), "minimax"),
        (re.compile(r"^dashscope/qwen"), "qwen"),
        # Alibaba's own non-Qwen-branded model; Qwen is the Alibaba family.
        (re.compile(r"^dashscope/decision-model$"), "qwen"),
        (re.compile(r"^(?:volcengine|byteplus|new-api|ecloud_aicc)/(?:doubao-|dola-|dreamina-)?seed(?:ance|ream)-"), "seed"),
    )

    @classmethod
    def resolve_model_family(cls, model_key: str, provider: str) -> str | None:
        """Return the model family for an exported key, or None if unresolved."""
        for pattern, family in cls._MODEL_FAMILY_PATTERNS:
            if pattern.search(model_key):
                return family
        return cls._SINGLE_FAMILY_PROVIDERS.get(provider)

    @classmethod
    def resolve_provider(cls, model_key: str, litellm_provider: str | None) -> str:
        """Top-level provider: an explicit key prefix wins, else the route provider."""
        key = model_key.lower()
        for prefix, provider in cls.PROVIDER_BY_KEY_PREFIX.items():
            if key.startswith(prefix):
                return provider
        return cls.map_provider_name(litellm_provider)

    @classmethod
    def is_self_hosted(cls, model_key: str, provider: str) -> bool:
        return provider == "articulm" or model_key in cls.SELF_HOSTED_KEYS

    @classmethod
    def filter_model(cls, model_key: str, model_data: dict[str, Any]) -> dict[str, Any] | None:
        """
        Filter a single model and return transformed data if it passes all rules.

        Returns:
            dict with transformed model data if model passes filters, None otherwise
        """
        provider = model_data.get("litellm_provider")
        mode = model_data.get("mode")

        # Check provider support
        if not cls.is_provider_supported(provider):
            return None

        # Check mode support
        if not cls.is_mode_supported(mode):
            return None

        # Check exclusion rules
        if cls.should_exclude(model_key, provider):
            return None

        # Check price
        if cls.should_exclude_due_to_price(model_data):
            return None

        # Transform and return model data
        mapped_provider = cls.resolve_provider(model_key, provider)
        model_type = cls.map_mode_to_type(mode)
        friendly_name = cls.format_model_name(model_key, mapped_provider)
        default_available = cls.is_default_available(model_key, mapped_provider, model_type)

        record: dict[str, Any] = {
            "model_key": model_key,
            "provider": mapped_provider,
            "type": model_type,
            "model_family": cls.resolve_model_family(model_key, mapped_provider),
            "friendly_name": friendly_name,
            "is_default_available": default_available,
            "input_cost_per_token": model_data.get("input_cost_per_token"),
            "output_cost_per_token": model_data.get("output_cost_per_token"),
            "cache_read_input_token_cost": model_data.get("cache_read_input_token_cost"),
            "max_input_tokens": model_data.get("max_input_tokens"),
            "max_output_tokens": model_data.get("max_output_tokens"),
            "supports_vision": cls.resolve_supports_vision(
                model_key, mapped_provider, bool(model_data.get("supports_vision", False))
            ),
            "supports_function_calling": model_data.get("supports_function_calling", False),
            "supports_json_output": model_data.get("supports_json_mode", False),
        }
        # Emitted only where they apply, so every other record is unchanged.
        if cls.is_self_hosted(model_key, mapped_provider):
            if provider not in cls.PROTOCOLS:
                raise ValueError(
                    f"{model_key}: route {provider!r} is not in PROTOCOLS; "
                    "add it there (checked against the gateway) before exporting"
                )
            record["self_hosted"] = True
            record["protocol"] = provider
        record["raw_data"] = model_data
        return record

    @classmethod
    def apply_zai_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject z.ai-authoritative data into the upstream model dict.

        - Pre-staged SKUs (not present upstream) are added wholesale.
        - SKUs present upstream get the overlay merged on top (synth wins for
          any field z.ai considers authoritative, e.g. zai/glm-4.5v context).

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.ZAI_SYNTH_DATA.items():
            existing = merged.get(key)
            if existing is None:
                merged[key] = dict(synth)
            else:
                merged[key] = {**existing, **synth}
        return merged

    @classmethod
    def apply_anthropic_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Apply ANTHROPIC_SYNTH_DATA to the upstream dict.

        Two behaviours, keyed on whether upstream already carries the SKU:
          • Present upstream → overlay (``{**existing, **synth}``), for fields
            upstream gets wrong (such as the Opus 4.8 fast-mode flags) or
            time-boxed price patches. Remove each once upstream
            catches up.
          • Absent upstream → inject the synth entry wholesale, for complete
            pre-staged models. A partial overlay entry whose SKU is missing
            upstream would inject a broken record, so only pre-stage entries
            that are complete (carry ``litellm_provider``).

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.ANTHROPIC_SYNTH_DATA.items():
            existing = merged.get(key)
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_prestaged(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject each PRESTAGED record whose key upstream does not carry. A
        present upstream key always wins; the record is then inert.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, record in cls.PRESTAGED.items():
            merged.setdefault(key, dict(record))
        return merged

    @classmethod
    def apply_google_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject Google / Gemini SKUs newly published on ai.google.dev but not
        yet carried by BerriAI upstream (GOOGLE_SYNTH_DATA). Entries are
        complete litellm-style records; a present upstream key is overlaid,
        an absent one is injected wholesale. Remove an entry once upstream
        carries the same model, unless the entry also overrides a field
        upstream keeps differently (gemini-decision-1's `mode`): then trim it
        to the overriding fields instead.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.GOOGLE_SYNTH_DATA.items():
            existing = merged.get(key)
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_google_routed_prices(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Replace every price field of a routed Gemini model with its target's.

        A field is a price field when its name contains ``cost``. The source's
        own price fields are dropped first, so a tier the target lacks cannot
        linger at the old rate. Non-price fields are kept. A missing source or
        target leaves the entry untouched.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for source_key, target_key in cls.GOOGLE_ROUTED_PRICE_SOURCES.items():
            source, target = merged.get(source_key), merged.get(target_key)
            if source is None or target is None:
                continue
            kept = {k: v for k, v in source.items() if "cost" not in k}
            prices = {k: v for k, v in target.items() if "cost" in k}
            merged[source_key] = {**kept, **prices}
        return merged

    @classmethod
    def apply_google_unpublished_prices(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Drop the fields listed in GOOGLE_UNPUBLISHED_PRICE_FIELDS from each
        entry. Other fields are kept. A missing key is skipped.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, fields in cls.GOOGLE_UNPUBLISHED_PRICE_FIELDS.items():
            entry = merged.get(key)
            if entry is None:
                continue
            merged[key] = {f: v for f, v in entry.items() if f not in fields}
        return merged

    @classmethod
    def apply_deepseek_alias(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Mirror canonical deepseek/* entries onto project alias keys.

        For each row in ``DEEPSEEK_ALIAS_SOURCES`` the source entry is copied
        verbatim. The namespace does not change, so unlike
        ``apply_newapi_synth`` nothing is overridden — the alias is a copy of
        its source and therefore cannot carry a different price.

        A missing source means the alias is skipped rather than injected
        half-formed, so a vanished source surfaces as a missing model instead
        of a stale duplicate.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for alias_key, source_key in cls.DEEPSEEK_ALIAS_SOURCES.items():
            source = merged.get(source_key)
            if source is None:
                continue
            merged[alias_key] = dict(source)
        return merged

    @classmethod
    def apply_gateway_endpoints(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Merge GATEWAY_ENDPOINTS into each model's supported_endpoints,
        keeping upstream's order and appending only what is missing. A model
        absent from ``models`` is skipped.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, extra in cls.GATEWAY_ENDPOINTS.items():
            entry = merged.get(key)
            if entry is None:
                continue
            current = list(entry.get("supported_endpoints") or [])
            merged[key] = {**entry, "supported_endpoints": current + [e for e in extra if e not in current]}
        return merged

    @classmethod
    def apply_capability_mirrors(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Replace each mirror target's supports_* flags with its source's.

        Runs after every vendor synth so sources are fully resolved (upstream
        + overlays + allowlisted overrides). The target's own supports_* are
        dropped first, so a flag the source lacks cannot survive on the target.
        A missing target or source is skipped rather than half-built.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for target_key, source_key in cls.CAPABILITY_MIRRORS.items():
            target, source = merged.get(target_key), merged.get(source_key)
            if target is None or source is None:
                continue
            merged[target_key] = {
                **{f: v for f, v in target.items() if not f.startswith("supports_")},
                **{f: v for f, v in source.items() if f.startswith("supports_")},
            }
        return merged

    @classmethod
    def apply_moonshot_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject Moonshot / Kimi SKUs published on platform.kimi.ai but not yet
        carried by BerriAI upstream (MOONSHOT_SYNTH_DATA). Complete litellm-style
        entries; injected wholesale when absent, overlaid when present. Remove an
        entry once upstream carries the same model.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.MOONSHOT_SYNTH_DATA.items():
            existing = merged.get(key)
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_articulm_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject ARTICULM_SYNTH_DATA. These keys never exist upstream; an
        upstream record of the same key would be overlaid, not replaced.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.ARTICULM_SYNTH_DATA.items():
            existing = merged.get(key)
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_typesafe_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Overlay TYPESAFE_SYNTH_DATA (capability flags only) onto the upstream
        typesafe/* records; an absent key is injected as-is.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.TYPESAFE_SYNTH_DATA.items():
            existing = merged.get(key)
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_bigmodel_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject bigmodel/* SKUs and mirror pricing from their sibling zai/* entry.

        Prerequisite: must run after ``apply_zai_synth`` so the ``zai/*``
        entries in ``models`` already reflect z.ai's authoritative prices.
        ``filter_all_models`` / ``get_filter_stats`` enforce this ordering.

        For each ``bigmodel/<sku>``:
          1. Merge BIGMODEL_SYNTH_DATA metadata (context, capabilities).
          2. Mirror ``input_cost_per_token`` / ``output_cost_per_token`` /
             ``cache_read_input_token_cost`` from the matching ``zai/<sku>``.

        Mirroring runs last so it always wins over any stale upstream values.
        If the sibling zai SKU lacks a price field, that field is simply not
        set on the bigmodel SKU — the model then fails the zero-price filter
        downstream, surfacing the gap instead of silently exporting bad data.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.BIGMODEL_SYNTH_DATA.items():
            # Resolve sibling zai key: "bigmodel/glm-5" → "zai/glm-5"
            zai_key = "zai/" + key.split("/", 1)[1]
            zai_entry = merged.get(zai_key) or {}
            mirrored = {
                field: zai_entry[field]
                for field in cls._BIGMODEL_MIRRORED_PRICE_FIELDS
                if field in zai_entry
            }
            existing = merged.get(key) or {}
            merged[key] = {**existing, **synth, **mirrored}
        return merged

    @classmethod
    def apply_openai_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Overlay OpenAI-authoritative GPT-5 pricing onto the upstream dict.

        LiteLLM upstream trailed OpenAI's July 2026 GPT-5 pricing refresh, so
        OPENAI_SYNTH_DATA carries the officially-published corrections and the
        billing fields absent upstream. The overlay is additive — synth wins on
        any overlapping key, but keys the project already carries and synth does
        not touch (e.g. supported_endpoints, extra supports_* flags) survive.

        Two behaviours, keyed on whether upstream already carries the SKU —
        same contract as apply_anthropic_synth:
          • Present upstream → overlay (``{**existing, **synth}``). Used for
            partial corrections such as the gpt-6-astra context fix.
          • Absent upstream → inject the synth entry wholesale, for complete
            pre-staged models (none at present). A partial overlay whose SKU is missing
            upstream would inject a broken record, so only pre-stage entries
            that are complete (carry ``litellm_provider``).

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.OPENAI_SYNTH_DATA.items():
            existing = merged.get(key)
            # Overlay when upstream carries the SKU (partial corrections like
            # the gpt-5.5 priority tier); inject wholesale when absent (complete
            # pre-staged entries such as tts-1 / tts-1-hd). Only pre-stage
            # entries that are complete (carry litellm_provider).
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_dashscope_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Apply DASHSCOPE_SYNTH_DATA (Alibaba Cloud Model Studio / 百炼).

        Entries are injected wholesale when absent upstream (qwen3.7-flash,
        qwen3.8-2.4t-a95b) and overlaid when present (qwen3.7-plus's
        discounted tiered prices), with the official Model Studio pricing
        page as the source of truth.

        Prices are the **International USD** tariff, matching the convention
        upstream already uses for ``dashscope/*``; the domestic 百炼 CNY
        tariff is a separate book and is deliberately not mixed in.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.DASHSCOPE_SYNTH_DATA.items():
            existing = merged.get(key)
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_volcengine_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject Volcengine Seedance video SKUs not yet on LiteLLM upstream.

        Upstream BerriAI/litellm/main carries only chat / embedding doubao
        SKUs under ``volcengine/*`` today; the six Seedance 2.0 video
        entries are pre-staged from the official Volcengine pricing page
        (https://www.volcengine.com/docs/82379/1544106). When upstream
        eventually publishes any of these keys, ``VOLCENGINE_SYNTH_DATA``
        continues to overlay on top — Volcengine remains the source of
        truth for video pricing.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.VOLCENGINE_SYNTH_DATA.items():
            existing = merged.get(key)
            if existing is None:
                merged[key] = dict(synth)
            else:
                merged[key] = {**existing, **synth}
        return merged

    @classmethod
    def apply_byteplus_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Inject BytePlus (overseas) Dreamina Seedance video SKUs.

        Upstream BerriAI/litellm/main carries no Seedance keys at all, so all
        eight entries in ``BYTEPLUS_SYNTH_DATA`` are pre-staged from the
        official BytePlus ModelArk pricing page
        (https://docs.byteplus.com/en/docs/ModelArk/1544106). Injected
        wholesale when absent, overlaid when present — BytePlus stays the
        source of truth for the overseas tariff.

        These are independent SKUs, NOT mirrors of ``volcengine/*``: BytePlus
        publishes USD natively at list prices ~6-8% above the CNY-derived
        domestic ones, so no FX conversion and no mirror mapping applies.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, synth in cls.BYTEPLUS_SYNTH_DATA.items():
            existing = merged.get(key)
            merged[key] = dict(synth) if existing is None else {**existing, **synth}
        return merged

    @classmethod
    def apply_newapi_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Mirror authoritative <vendor>/<sku> entries onto new-api/<sku>.

        new-api is a routing-layer aggregator; each ``new-api/<sku>`` here
        is a duplicate of some already-populated source entry. This method
        MUST run after every other vendor synth so those sources are
        already in ``models`` (``filter_all_models`` /
        ``get_filter_stats`` enforce the ordering).

        For each whitelisted ``new-api/<sku>``:
          1. Look up the source key in ``NEWAPI_MIRROR_SOURCES``.
          2. Copy the source's raw entry verbatim, then override
             ``litellm_provider = "new-api"`` so downstream picks the
             new-api provider.
          3. If the source is missing, skip — the mirror silently
             disappears, surfacing the gap via the whitelist's
             zero-price / unsupported-provider drop instead of exporting
             stale duplicated data.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, source_key in cls.NEWAPI_MIRROR_SOURCES.items():
            source = merged.get(source_key)
            if source is None:
                continue
            mirrored = dict(source)
            mirrored["litellm_provider"] = "new-api"
            merged[key] = mirrored
        return merged

    @classmethod
    def apply_ecloud_aicc_synth(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Mirror authoritative <vendor>/<sku> entries onto ecloud_aicc/<sku>.

        Structurally identical to ``apply_newapi_synth`` — a catalogue-layer
        aggregator mirror. Must run after every other vendor synth so the
        source entries are already populated in ``models``.

        For each whitelisted ``ecloud_aicc/<sku>``:
          1. Look up the source key in ``ECLOUD_AICC_MIRROR_SOURCES``.
          2. Copy the source's raw entry verbatim, then override
             ``litellm_provider = "ecloud_aicc"`` so downstream picks the
             ecloud_aicc provider.
          3. If the source is missing, skip — surfaces the gap via the
             standard downstream drops instead of exporting stale data.

        Does not mutate the input.
        """
        merged: dict[str, Any] = dict(models)
        for key, source_key in cls.ECLOUD_AICC_MIRROR_SOURCES.items():
            source = merged.get(source_key)
            if source is None:
                continue
            mirrored = dict(source)
            mirrored["litellm_provider"] = "ecloud_aicc"
            merged[key] = mirrored
        return merged

    # ── Capability overrides ─────────────────────────────────────────────
    # The ONLY place a synth table may set a supports_* flag on a key that
    # upstream already carries. capability_check.py enforces it: a synth flag
    # on an upstream-present key must differ from upstream AND appear here,
    # with the vendor source that justifies it. See README "Capability flags".
    _SRC_ZAI_EFFORT = (
        "https://docs.z.ai/guides/capabilities/thinking (2026-09-30): reasoning_effort "
        "'is only supported by GLM-5.2 and above', values max / high, and low "
        "'only supported by GLM-5.3 and GLM-5.3-FLASH'. Upstream leaves it undefined."
    )
    _SRC_ZAI_45_THINKING = (
        "https://docs.z.ai/guides/llm/glm-4.5 (2026-09-30) lists Thinking / Deep Thinking; "
        "the z.ai overview maps GLM-4.5-X, -Air and -AirX to that same guide. "
        "Upstream leaves it undefined."
    )
    _SRC_ZAI_45V_THINKING = (
        "https://docs.z.ai/guides/capabilities/thinking (2026-09-30): 'GLM-4.5V use forced "
        "thinking'; overview tags it 'Flexible Reasoning'. Upstream leaves it undefined."
    )
    _SRC_ZAI_45_CACHE = (
        "https://docs.z.ai/guides/llm/glm-4.5 (2026-09-30) lists Context Caching, and "
        "https://docs.z.ai/guides/overview/pricing publishes a cached-input price for every "
        "GLM-4.5-family SKU. Upstream leaves it undefined."
    )
    _SRC_KIMI_K31_PRO = (
        "https://platform.kimi.ai/docs/guide/kimi-k3-1-pro-quickstart (2026-10-26) documents "
        "tool_choice, reasoning_effort low / high / max (default max) and video input. "
        "Upstream leaves all three undefined."
    )

    _SRC_GPT_IMAGE_NO_PDF = (
        "https://developers.openai.com/api/docs/models (2026-09-30): every gpt-image model page "
        "(gpt-image-1, -1-mini, -1.5, -2, -2.5-sunburst, -2.5-flare) states 'Input modalities: "
        "text, image', and the image-generation guide never mentions PDF input. Upstream sets "
        "supports_pdf_input=true on four of them; a forwarded true would let PDFs through."
    )
    _SRC_GEMINI_31_FLASH_LITE_IMAGE_MINIMAL = (
        "https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite-image (2026-09-30): "
        "capability table 'Thinking: Supported (minimal and high)'. Upstream leaves it undefined."
    )

    _SRC_GEMINI_25_FLASH_IMAGE = (
        "https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash-image (2026-09-30): "
        "capability table 'Caching: Not supported'; 'Inputs: Image and Text' (no PDF). "
        "Upstream sets both flags true."
    )
    _SRC_KIMI_K3_EFFORT = (
        "https://platform.kimi.ai/docs/guide/kimi-k3-quickstart (2026-09-30): 'Reasoning "
        "effort supports `low`, `high`, and `max` (default `max`)'. Upstream records the "
        "levels in reasoning_effort_levels but leaves supports_max_reasoning_effort undefined, "
        "so LiteLLM would reject the vendor's own default."
    )

    _SRC_TYPESAFE_JEV_IMAGES = (
        "https://docs.typesafe.ai/models (2026-11-14): 'Input: Text, images' for jev-1.14.0 and "
        "jev-1.13.0; 'It also reads PNG and JPEG images anywhere in the request'. jev-latest and "
        "jev-preview are aliases of jev-1.14.0. Upstream leaves supports_vision undefined."
    )

    _SRC_OPUS_48_NO_FAST = (
        "https://platform.claude.com/docs/en/build-with-claude/fast-mode (2026-12-01): 'Fast "
        "mode is available on Claude Fable 5.2, Claude Mythos 5.2, and Claude Opus 5.5. Fast "
        "mode is in research preview on Claude Opus 5.' No Opus 4.8 row in the fast-mode price "
        "table. The pinned upstream still sets both flags true."
    )

    CAPABILITY_OVERRIDES: dict[tuple[str, str], str] = {
        ("claude-opus-4-8", "supports_fast_mode"): _SRC_OPUS_48_NO_FAST,
        ("claude-opus-4-8", "supports_speed"): _SRC_OPUS_48_NO_FAST,
        ("claude-opus-4-6", "supports_speed"): _SRC_OPUS_48_NO_FAST,
        **dict.fromkeys(
            [
                (k, "supports_vision")
                for k in ("typesafe/jev-1.14.0", "typesafe/jev-1.13.0", "typesafe/jev-latest", "typesafe/jev-preview")
            ],
            _SRC_TYPESAFE_JEV_IMAGES,
        ),
        ("gemini/gemini-2.5-flash-image", "supports_prompt_caching"): _SRC_GEMINI_25_FLASH_IMAGE,
        ("gemini/gemini-2.5-flash-image", "supports_pdf_input"): _SRC_GEMINI_25_FLASH_IMAGE,
        ("moonshot/kimi-k3", "supports_max_reasoning_effort"): _SRC_KIMI_K3_EFFORT,
        **dict.fromkeys(
            [
                (k, "supports_pdf_input")
                for k in ("gpt-image-2", "gpt-image-2.5-sunburst", "gpt-image-2.5-flare")
            ],
            _SRC_GPT_IMAGE_NO_PDF,
        ),
        ("gemini/gemini-3.1-flash-lite-image", "supports_minimal_reasoning_effort"): (
            _SRC_GEMINI_31_FLASH_LITE_IMAGE_MINIMAL
        ),
        ("zai/glm-5.3-flash", "supports_max_reasoning_effort"): _SRC_ZAI_EFFORT,
        ("zai/glm-5.3-flash", "supports_low_reasoning_effort"): _SRC_ZAI_EFFORT,
        ("zai/glm-5.3", "supports_max_reasoning_effort"): _SRC_ZAI_EFFORT,
        ("zai/glm-5.3", "supports_low_reasoning_effort"): _SRC_ZAI_EFFORT,
        ("zai/glm-5.2", "supports_max_reasoning_effort"): _SRC_ZAI_EFFORT,
        # dict.fromkeys, not a comprehension: a comprehension body cannot see
        # class-scope names such as _SRC_ZAI_45_THINKING.
        **dict.fromkeys(
            [(k, "supports_reasoning") for k in ("zai/glm-4.5", "zai/glm-4.5-x", "zai/glm-4.5-air", "zai/glm-4.5-airx")],
            _SRC_ZAI_45_THINKING,
        ),
        ("zai/glm-4.5v", "supports_reasoning"): _SRC_ZAI_45V_THINKING,
        **dict.fromkeys(
            [
                (k, "supports_prompt_caching")
                for k in ("zai/glm-4.5", "zai/glm-4.5-x", "zai/glm-4.5-air", "zai/glm-4.5-airx", "zai/glm-4.5v")
            ],
            _SRC_ZAI_45_CACHE,
        ),
        **dict.fromkeys(
            [
                ("moonshot/kimi-k3.1-pro", f)
                for f in ("supports_tool_choice", "supports_max_reasoning_effort", "supports_video_input")
            ],
            _SRC_KIMI_K31_PRO,
        ),
    }

    # ── Capability mirrors ───────────────────────────────────────────────
    # <target key> -> <source key>. apply_capability_mirrors replaces every
    # supports_* flag on the target with the source's, so a model the vendor
    # says is "the same model" cannot drift from it. Targets must not carry
    # supports_* of their own (tests/test_policy.py enforces it).
    # Routes a proxy may serve for a model beyond the ones upstream lists,
    # merged into supported_endpoints by
    # apply_gateway_endpoints. Merged, not replaced, so an endpoint upstream
    # adds later still comes through.
    #
    # /v1/decisions and /v1/systemone are two request formats for the same
    # kind of call ("input" = OpenAI, "state" = System One), so each decision
    # model is listed on both routes, whatever its vendor natively hosts
    # (OpenAI and Google: /v1/decisions; TypeSafe and DashScope: /v1/systemone).
    _DECISION_ENDPOINTS = ("/v1/decisions", "/v1/systemone")
    GATEWAY_ENDPOINTS: dict[str, tuple[str, ...]] = dict.fromkeys(
        ["gpt-6-luna", "gemini/gemini-decision-1", "dashscope/decision-model", *sorted(TYPESAFE_ALLOWED_KEYS)],
        _DECISION_ENDPOINTS,
    )

    CAPABILITY_MIRRORS: dict[str, str] = {
        # bigmodel/* is the domestic gateway for the same GLM models as zai/*.
        **{key: "zai/" + key.split("/", 1)[1] for key in BIGMODEL_SYNTH_DATA},
        # "the same model as Kimi K2.7 Code, but with an output speed of
        # approximately 180 Tokens/s" — platform.kimi.ai chat-k27-code pricing.
        "moonshot/kimi-k2.7-code-highspeed": "moonshot/kimi-k2.7-code",
        # "Kimi K3.1 Pro Highspeed, which delivers 2-3x the speed of K3.1 Pro"
        # — platform.kimi.ai kimi-k3-1-pro-quickstart.
        "moonshot/kimi-k3.1-pro-highspeed": "moonshot/kimi-k3.1-pro",
        # An Anthropic alias and its dated snapshot are one model. Upstream
        # sets supports_web_search from the Models API, which lists only one
        # id of each pair, so the other side read as unsupported. Source is
        # whichever side upstream flagged.
        "claude-haiku-4-5": "claude-haiku-4-5-20251001",
        "claude-opus-4-5": "claude-opus-4-5-20251101",
        "claude-opus-4-6-20260205": "claude-opus-4-6",
        "claude-opus-4-7-20260416": "claude-opus-4-7",
    }

    # Synth/overlay pipeline, applied in order by filter_all_models and
    # get_filter_stats. Both call sites share this list so the two cannot
    # drift — the stats.passed == len(filter_all_models) invariant depends
    # on them running exactly the same steps.
    SYNTH_PIPELINE: tuple = ()  # populated below the class body

    @classmethod
    def filter_all_models(cls, models: dict[str, Any]) -> dict[str, dict[str, Any]]:
        """
        Filter all models and return a dict of valid models.

        Returns:
            dict mapping model_key to transformed model data
        """
        # Order matters and is now explicit. Mirror/alias steps must run
        # after whatever populates their sources: apply_deepseek_alias after
        # the vendor synths, and the two aggregator mirrors
        # (new-api, ecloud_aicc) last of all. Previously this was a
        # ten-deep nested call whose indentation had drifted out of step
        # with its parentheses; a flat pipeline is the same computation and
        # makes an insertion a one-line change.
        enriched = models
        for step in cls.SYNTH_PIPELINE:
            enriched = step.__func__(cls, enriched)
        filtered: dict[str, dict[str, Any]] = {}

        for model_key, model_data in enriched.items():
            result = cls.filter_model(model_key, model_data)
            if result:
                filtered[model_key] = result

        return filtered

    @classmethod
    def get_filter_stats(cls, models: dict[str, Any]) -> dict[str, Any]:
        """
        Get statistics about the filtering process.

        Mirrors filter_model's pipeline exactly so passed == len(filter_all_models(models)).
        """
        # Order matters and is now explicit. Mirror/alias steps must run
        # after whatever populates their sources: apply_deepseek_alias after
        # the vendor synths, and the two aggregator mirrors
        # (new-api, ecloud_aicc) last of all. Previously this was a
        # ten-deep nested call whose indentation had drifted out of step
        # with its parentheses; a flat pipeline is the same computation and
        # makes an insertion a one-line change.
        enriched = models
        for step in cls.SYNTH_PIPELINE:
            enriched = step.__func__(cls, enriched)
        total = len(enriched)
        passed = 0
        excluded_by_rule: dict[str, int] = {
            "unsupported_provider": 0,
            "unsupported_mode": 0,
            "provider_exclusion": 0,
            "global_exclusion": 0,
            "date_pattern": 0,
            "exact_match": 0,
            "zero_price": 0,
        }

        for model_key, model_data in enriched.items():
            provider = model_data.get("litellm_provider")
            mode = model_data.get("mode")

            if not cls.is_provider_supported(provider):
                excluded_by_rule["unsupported_provider"] += 1
                continue

            if not cls.is_mode_supported(mode):
                excluded_by_rule["unsupported_mode"] += 1
                continue

            excluded, reason = cls.should_exclude_with_reason(model_key, provider)
            if excluded:
                # reason is one of the bucket keys above
                excluded_by_rule[reason] += 1  # type: ignore[index]
                continue

            if cls.should_exclude_due_to_price(model_data):
                excluded_by_rule["zero_price"] += 1
                continue

            passed += 1

        return {
            "total": total,
            "passed": passed,
            "excluded": total - passed,
            "excluded_by_rule": excluded_by_rule,
        }


# Convenience functions for direct import
def should_exclude(model_key: str, provider: str | None = None) -> bool:
    """Check if a model should be excluded."""
    return ModelSyncRules.should_exclude(model_key, provider)


def format_model_name(model_key: str, provider: str) -> str:
    """Format model key to friendly display name."""
    return ModelSyncRules.format_model_name(model_key, provider)


def is_default_available(model_key: str, provider: str, model_type: str = "language") -> bool:
    """Check if a model is default available."""
    return ModelSyncRules.is_default_available(model_key, provider, model_type)


def filter_model(model_key: str, model_data: dict[str, Any]) -> dict[str, Any] | None:
    """Filter and transform a single model."""
    return ModelSyncRules.filter_model(model_key, model_data)


# Populated after the class body because the members are classmethod objects.
# Inside-out order of the former nested expression, with apply_deepseek_alias
# inserted after the vendor synths that could populate its source.
ModelSyncRules.SYNTH_PIPELINE = (
    ModelSyncRules.__dict__["apply_prestaged"],  # first: overlays apply on top
    ModelSyncRules.__dict__["apply_openai_synth"],
    ModelSyncRules.__dict__["apply_moonshot_synth"],
    ModelSyncRules.__dict__["apply_google_synth"],
    ModelSyncRules.__dict__["apply_google_routed_prices"],  # after google synth
    ModelSyncRules.__dict__["apply_google_unpublished_prices"],  # after google synth
    ModelSyncRules.__dict__["apply_zai_synth"],
    ModelSyncRules.__dict__["apply_bigmodel_synth"],
    ModelSyncRules.__dict__["apply_deepseek_alias"],
    ModelSyncRules.__dict__["apply_volcengine_synth"],
    ModelSyncRules.__dict__["apply_dashscope_synth"],
    ModelSyncRules.__dict__["apply_byteplus_synth"],
    ModelSyncRules.__dict__["apply_anthropic_synth"],
    ModelSyncRules.__dict__["apply_typesafe_synth"],
    ModelSyncRules.__dict__["apply_articulm_synth"],
    ModelSyncRules.__dict__["apply_gateway_endpoints"],  # after all vendor synths
    ModelSyncRules.__dict__["apply_capability_mirrors"],  # after all vendor synths
    ModelSyncRules.__dict__["apply_newapi_synth"],
    ModelSyncRules.__dict__["apply_ecloud_aicc_synth"],
)


def filter_all_models(models: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Filter all models and return valid ones."""
    return ModelSyncRules.filter_all_models(models)
