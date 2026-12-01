"""Assertions on the committed export and on the policy tables themselves."""

import re

import pytest

from model_sync_rules import ModelSyncRules

CLAUDE_OPUS_5_REQUIRED = (
    "supports_adaptive_thinking",
    "supports_output_config",
    "supports_xhigh_reasoning_effort",
    "supports_max_reasoning_effort",
)


def test_claude_opus_5_keeps_its_thinking_and_effort_flags(exported_models):
    # These came from a hand-written pre-staged entry until upstream caught up;
    # retiring that entry must not lose them.
    raw = exported_models["claude-opus-5"]["raw_data"]
    for flag in CLAUDE_OPUS_5_REQUIRED:
        assert raw.get(flag) is True, f"claude-opus-5 {flag} = {raw.get(flag)!r}"


def test_gpt_5_1_does_not_advertise_minimal_reasoning_effort(exported_models):
    # OpenAI: "Reasoning.effort supports: none (default), low, medium, and high."
    raw = exported_models["gpt-5.1"]["raw_data"]
    if raw.get("supports_minimal_reasoning_effort") is True:
        assert ("gpt-5.1", "supports_minimal_reasoning_effort") in ModelSyncRules.CAPABILITY_OVERRIDES


def test_every_capability_override_cites_a_vendor_url():
    for pair, source in ModelSyncRules.CAPABILITY_OVERRIDES.items():
        assert "https://" in source, f"{pair} has no vendor URL in its justification"


def test_bigmodel_capabilities_are_derived_not_written():
    for key, entry in ModelSyncRules.BIGMODEL_SYNTH_DATA.items():
        written = sorted(f for f in entry if f.startswith("supports_"))
        assert not written, f"{key} hand-writes {written}; capabilities come from CAPABILITY_MIRRORS"


def test_every_mirror_target_matches_its_source(exported_models):
    for target, source in ModelSyncRules.CAPABILITY_MIRRORS.items():
        if target not in exported_models:
            continue
        assert source in exported_models, f"{target} is exported but its mirror source {source} is not"
        caps = lambda key: {f: v for f, v in exported_models[key]["raw_data"].items() if f.startswith("supports_")}
        assert caps(target) == caps(source), f"{target} drifted from {source}"


def test_mirror_targets_hand_write_no_capabilities():
    tables = {n: getattr(ModelSyncRules, n) for n in dir(ModelSyncRules) if n.endswith("_SYNTH_DATA")}
    for target in ModelSyncRules.CAPABILITY_MIRRORS:
        for name, table in tables.items():
            written = sorted(f for f in table.get(target, {}) if f.startswith("supports_"))
            assert not written, f"{name}[{target!r}] writes {written}, which the mirror would overwrite"


def test_no_exported_model_is_a_stale_gpt_image_pdf_true(exported_models):
    # Every gpt-image model page: "Input modalities: text, image".
    for key, model in exported_models.items():
        if key.startswith("gpt-image"):
            assert model["raw_data"].get("supports_pdf_input") is not True, key


def test_every_apply_step_is_in_the_synth_pipeline():
    # A new apply_* classmethod that is never wired into SYNTH_PIPELINE is a
    # silent no-op: its overlay would simply never run.
    defined = {n for n, v in vars(ModelSyncRules).items() if n.startswith("apply_") and isinstance(v, classmethod)}
    wired = [step.__func__.__name__ for step in ModelSyncRules.SYNTH_PIPELINE]
    assert defined == set(wired), f"not wired: {sorted(defined - set(wired))}"
    assert len(wired) == len(set(wired)), "a step runs twice"


def test_known_stale_trues_stay_fixed(exported_models):
    # Each was confirmed against the vendor page and was wrong upstream.
    for key, flag in [
        ("gemini/gemini-2.5-flash-image", "supports_prompt_caching"),
        ("gemini/gemini-2.5-flash-image", "supports_pdf_input"),
        ("gpt-5.1", "supports_minimal_reasoning_effort"),
    ]:
        assert exported_models[key]["raw_data"].get(flag) is not True, f"{key} {flag}"


def test_named_gemini_families_are_title_cased():
    # The Gemini formatter assumed a version number first; "nano" in
    # gemini-nano-banana-2.1 was left lowercase as if it were the version.
    assert ModelSyncRules.format_model_name("gemini/gemini-nano-banana-2.1", "google") == "Gemini Nano Banana 2.1"
    assert ModelSyncRules.format_model_name("gemini/gemini-3.1-flash-lite", "google") == "Gemini 3.1 Flash-Lite"


def test_claude_aliases_share_capabilities_with_their_dated_snapshot(exported_models):
    # One model, two ids. Upstream's Models API-sourced flags once covered
    # only one side of five pairs; CAPABILITY_MIRRORS closes that, and this
    # catches a new pair before it ships split.
    caps = lambda key: {f: v for f, v in exported_models[key]["raw_data"].items() if f.startswith("supports_")}
    for key in exported_models:
        m = re.fullmatch(r"(claude-.+)-\d{8}", key)
        if m and m.group(1) in exported_models:
            assert caps(key) == caps(m.group(1)), f"{key} and {m.group(1)} disagree"


def test_decision_models_export_as_decision_type_on_both_routes(exported_models):
    for key in ModelSyncRules.TYPESAFE_ALLOWED_KEYS:
        entry = exported_models[key]
        assert entry["type"] == "decision", key
        # Billed per input token only; a zero output price must not drop it.
        assert entry["raw_data"]["input_cost_per_token"] > 0
        assert entry["raw_data"]["output_cost_per_token"] == 0
    for key in ModelSyncRules.GATEWAY_ENDPOINTS:
        endpoints = exported_models[key]["raw_data"]["supported_endpoints"]
        assert {"/v1/decisions", "/v1/systemone"} <= set(endpoints), key


def test_gateway_endpoints_merge_without_dropping_or_duplicating():
    models = {
        "gpt-6-luna": {"supported_endpoints": ["/v1/chat/completions", "/v1/decisions"]},
        "typesafe/jev-latest": {"mode": "evaluation"},
    }
    merged = ModelSyncRules.apply_gateway_endpoints(models)
    assert merged["gpt-6-luna"]["supported_endpoints"] == ["/v1/chat/completions", "/v1/decisions", "/v1/systemone"]
    assert merged["typesafe/jev-latest"]["supported_endpoints"] == ["/v1/decisions", "/v1/systemone"]
    assert "supported_endpoints" not in models["typesafe/jev-latest"], "input was mutated"


def test_routed_gemini_models_carry_exactly_their_targets_prices():
    models = {
        "gemini/gemini-3.5-flash": {
            "mode": "chat",
            "input_cost_per_token": 1.5e-06,
            "input_cost_per_audio_token": 1.5e-06,
        },
        "gemini/gemini-3.6-flash": {"mode": "chat", "input_cost_per_token": 7.5e-07},
    }
    merged = ModelSyncRules.apply_google_routed_prices(models)
    # The source's own tier the target lacks must not linger at the old rate.
    assert merged["gemini/gemini-3.5-flash"] == {"mode": "chat", "input_cost_per_token": 7.5e-07}
    assert models["gemini/gemini-3.5-flash"]["input_cost_per_token"] == 1.5e-06, "input was mutated"


def test_routed_gemini_models_match_their_targets_in_the_export(exported_models):
    def prices(key):
        return {k: v for k, v in exported_models[key]["raw_data"].items() if "cost" in k}

    for source, target in ModelSyncRules.GOOGLE_ROUTED_PRICE_SOURCES.items():
        assert prices(source) == prices(target), source


def test_byteplus_names_follow_each_id_brand():
    fmt = ModelSyncRules.format_model_name
    assert fmt("byteplus/dreamina-seedance-2-0-fast-260128", "byteplus") == "Dreamina Seedance 2.0 Fast"
    assert fmt("byteplus/dola-seedream-5-0-pro-260628", "byteplus") == "Dola Seedream 5.0 Pro"
    assert fmt("byteplus/seedream-4-5", "byteplus") == "Seedream 4.5"


def test_byteplus_aliases_share_their_dated_price(exported_models):
    # Every BytePlus alias is a hand-written copy of its dated record, so a
    # price edit that misses one of the pair must fail here.
    for key in ModelSyncRules.BYTEPLUS_ALLOWED_KEYS:
        dated = re.match(r"^(byteplus/(?:(?:dola-)?seedream|dreamina-seedance)-.+)-\d{6}$", key)
        if dated:
            assert exported_models[key]["raw_data"] == exported_models[dated.group(1)]["raw_data"], key


def test_jev_names_follow_typesafe_docs():
    assert ModelSyncRules.format_model_name("typesafe/jev-1.13.0", "typesafe") == "Jev 1.13"
    assert ModelSyncRules.format_model_name("typesafe/jev-latest", "typesafe") == "Jev Latest"


def test_prestaged_records_never_override_upstream():
    # A pre-staged record carries the price on the day it was written. Once
    # upstream carries the model, upstream must win, or a dated price change
    # (Gemini 4 Argon doubles on 2026-12-01) would be pinned stale.
    for key, record in ModelSyncRules.PRESTAGED.items():
        upstream = {"litellm_provider": record["litellm_provider"], "mode": "chat", "input_cost_per_token": 9e-06}
        assert ModelSyncRules.apply_prestaged({key: upstream})[key] == upstream
        assert ModelSyncRules.apply_prestaged({})[key] == record


def test_gpt_6_1_terra_carries_the_context_window_not_max_input(exported_models):
    raw = exported_models["gpt-6.1-terra"]["raw_data"]
    assert raw["max_input_tokens"] == 1050000
    assert raw["cache_creation_input_token_cost_above_12hr"] == pytest.approx(2.5e-06)


@pytest.mark.parametrize(
    "key, standard, long_context",
    [
        # (input, cached, output) per token, <=272K and >272K, from the
        # OpenAI pricing page on 2026-11-18.
        ("gpt-6.2-astra", (8e-06, 4e-07, 4e-05), (1.6e-05, 8e-07, 6e-05)),
        ("gpt-6.2-sol", (2e-06, 1e-07, 1e-05), (4e-06, 2e-07, 1.5e-05)),
        ("gpt-6.2-astra-law", (8e-06, 4e-07, 4e-05), (1.6e-05, 8e-07, 6e-05)),
    ],
)
def test_gpt_6_2_prestaged_tariff(exported_models, key, standard, long_context):
    raw = exported_models[key]["raw_data"]
    assert (raw["input_cost_per_token"], raw["cache_read_input_token_cost"], raw["output_cost_per_token"]) == pytest.approx(standard)
    assert (
        raw["input_cost_per_token_above_272k_tokens"],
        raw["cache_read_input_token_cost_above_272k_tokens"],
        raw["output_cost_per_token_above_272k_tokens"],
    ) == pytest.approx(long_context)
    # Not in the Flex table; the family's fedramp field waits for the pin bump.
    assert not any(field.endswith("_flex") for field in raw), key
    assert "fedramp_uplift_multiplier" not in raw, key


@pytest.mark.parametrize(
    "key, cache_write, cache_write_long, batch_in, fast_in, ultrafast",
    [
        # Cache writes (30-minute) <=272K and >272K, Batch 50% and Fast 2x
        # input, Ultrafast 3x (input, output) until 2027-02-28.
        ("gpt-6.2-astra", 1e-05, 2e-05, 4e-06, 1.6e-05, (2.4e-05, 1.2e-04)),
        ("gpt-6.2-sol", 2.5e-06, 5e-06, 1e-06, 4e-06, (6e-06, 3e-05)),
    ],
)
def test_gpt_6_2_tier_prices(exported_models, key, cache_write, cache_write_long, batch_in, fast_in, ultrafast):
    raw = exported_models[key]["raw_data"]
    assert raw["cache_creation_input_token_cost"] == pytest.approx(cache_write)
    assert raw["cache_creation_input_token_cost_above_272k_tokens"] == pytest.approx(cache_write_long)
    assert raw["input_cost_per_token_batches"] == pytest.approx(batch_in)
    assert raw["input_cost_per_token_priority"] == pytest.approx(fast_in)
    assert (raw["input_cost_per_token_ultrafast"], raw["output_cost_per_token_ultrafast"]) == pytest.approx(ultrafast)


def test_gpt_6_2_astra_law_has_no_tier_prices(exported_models):
    # No Batch / Fast / Ultrafast rows for the legal configuration.
    raw = exported_models["gpt-6.2-astra-law"]["raw_data"]
    assert not any(field.endswith(("_batches", "_priority", "_ultrafast")) for field in raw)


def test_gpt_6_2_astra_and_sol_carry_the_context_window(exported_models):
    for key in ("gpt-6.2-astra", "gpt-6.2-sol"):
        assert exported_models[key]["raw_data"]["max_input_tokens"] == 1050000, key
    # 6.2 Astra Law has no model page; like gpt-6-astra-law it keeps upstream's 922,000.
    assert exported_models["gpt-6.2-astra-law"]["raw_data"]["max_input_tokens"] == 922000


@pytest.mark.parametrize(
    "key, standard, long_context, cache_write",
    [
        # (input, cached, output) per token, <=272K and >272K, and the
        # 30-minute cache write (None: no column), from the OpenAI pricing
        # page's healthcare rows on 2026-11-25.
        ("gpt-6.2-astra-healthcare", (8e-06, 4e-07, 4e-05), (1.6e-05, 8e-07, 6e-05), 1e-05),
        ("gpt-6.2-sol-healthcare", (2e-06, 1e-07, 1e-05), (4e-06, 2e-07, 1.5e-05), 2.5e-06),
        ("gpt-6-astra-healthcare", (1e-05, 1e-06, 5e-05), (2e-05, 2e-06, 7.5e-05), None),
        ("gpt-6.1-sol-healthcare", (2e-06, 1e-07, 1e-05), (4e-06, 2e-07, 1.5e-05), None),
    ],
)
def test_gpt_healthcare_prestaged_tariff(exported_models, key, standard, long_context, cache_write):
    entry = exported_models[key]
    raw = entry["raw_data"]
    assert entry["type"] == "language", key
    assert (raw["input_cost_per_token"], raw["cache_read_input_token_cost"], raw["output_cost_per_token"]) == pytest.approx(standard)
    assert (
        raw["input_cost_per_token_above_272k_tokens"],
        raw["cache_read_input_token_cost_above_272k_tokens"],
        raw["output_cost_per_token_above_272k_tokens"],
    ) == pytest.approx(long_context)
    assert raw.get("cache_creation_input_token_cost") == (pytest.approx(cache_write) if cache_write else None)
    # Fast table: 2x every row.
    assert raw["input_cost_per_token_priority"] == pytest.approx(2 * standard[0])
    assert raw["output_cost_per_token_above_272k_tokens_priority"] == pytest.approx(2 * long_context[2])
    # No Batch / Flex / Ultrafast rows; fedramp waits for the pin bump.
    assert not any(field.endswith(("_batches", "_flex", "_ultrafast")) for field in raw), key
    assert "fedramp_uplift_multiplier" not in raw, key
    assert raw["max_input_tokens"] == 922000, key


def test_glm_asr_2512_bills_per_token_with_a_per_second_fallback(exported_models):
    # zai holds the price ($3.00 / MTok, read from z.ai's $0.0024/minute;
    # output free; per-second fallback for responses without usage) and
    # bigmodel mirrors it, like every other bigmodel SKU.
    for key in ("zai/glm-asr-2512", "bigmodel/glm-asr-2512"):
        entry = exported_models[key]
        raw = entry["raw_data"]
        assert entry["type"] == "audio" and entry["friendly_name"] == "GLM-ASR-2512", key
        assert raw["input_cost_per_token"] == pytest.approx(3e-06), key
        assert raw["output_cost_per_token"] == 0.0, key
        assert raw["input_cost_per_second"] == pytest.approx(0.0024 / 60), key


def test_glm_embeddings_share_one_price_on_zai_and_bigmodel(exported_models):
    # zai holds bigmodel.cn's tariff (0.5 CNY / M, Batch 0.25, at 7.0) and
    # bigmodel mirrors it, so the two namespaces bill the same.
    for name, dims in (("embedding-3", 2048), ("embedding-2", 1024)):
        for key in ("zai/" + name, "bigmodel/" + name):
            entry = exported_models[key]
            raw = entry["raw_data"]
            assert entry["type"] == "embedding" and entry["friendly_name"] == name.capitalize(), key
            assert raw["input_cost_per_token"] == pytest.approx(0.5 / 7.0 / 1e6), key
            assert raw["input_cost_per_token_batches"] == pytest.approx(0.25 / 7.0 / 1e6), key
            assert raw["output_vector_size"] == dims, key


def test_gpt_6_astra_law_has_long_context_prices(exported_models):
    # Pricing page, "Legal model configurations": >272K $20 / $2.00 cached / $75 per M.
    raw = exported_models["gpt-6-astra-law"]["raw_data"]
    assert raw["input_cost_per_token_above_272k_tokens"] == pytest.approx(2e-05)
    assert raw["cache_read_input_token_cost_above_272k_tokens"] == pytest.approx(2e-06)
    assert raw["output_cost_per_token_above_272k_tokens"] == pytest.approx(7.5e-05)


def test_gpt_6_rosalind_matches_the_pricing_page(exported_models):
    # Specialized models table, promotional "at least through December 31, 2026":
    # short context $10 / $1.00 cached / $50, writes $12.50 (30m) / $25 (12h);
    # long context $20 / $2.00 / $75, writes $25 / $50.
    entry = exported_models["gpt-6-rosalind"]
    raw = entry["raw_data"]
    expected = {
        "input_cost_per_token": 1e-05,
        "cache_read_input_token_cost": 1e-06,
        "output_cost_per_token": 5e-05,
        "cache_creation_input_token_cost": 1.25e-05,
        "cache_creation_input_token_cost_above_12hr": 2.5e-05,
        "input_cost_per_token_above_272k_tokens": 2e-05,
        "cache_read_input_token_cost_above_272k_tokens": 2e-06,
        "output_cost_per_token_above_272k_tokens": 7.5e-05,
        "cache_creation_input_token_cost_above_272k_tokens": 2.5e-05,
        "cache_creation_input_token_cost_above_12hr_above_272k_tokens": 5e-05,
    }
    for field, value in expected.items():
        assert raw[field] == pytest.approx(value), field
    assert entry["input_cost_per_token"] == pytest.approx(1e-05)
    assert entry["output_cost_per_token"] == pytest.approx(5e-05)
    assert entry["cache_read_input_token_cost"] == pytest.approx(1e-06)


# ── model_family ──────────────────────────────────────────────────────────

MODEL_FAMILIES_V1 = {
    "openai", "anthropic", "google", "glm", "deepseek", "kimi", "qwen",
    "seed", "typesafe", "articulm", "minimax",
}


def test_model_family_set_is_frozen():
    # Consumers key reports on these values. Adding or renaming one is a
    # deliberate change: update this snapshot, the README table and tell
    # downstream in the changelog.
    assert set(ModelSyncRules.MODEL_FAMILIES) == MODEL_FAMILIES_V1


def test_every_family_mapping_targets_a_known_family():
    # Catches a typo in a mapping that no exported entry uses yet.
    targets = set(ModelSyncRules._SINGLE_FAMILY_PROVIDERS.values())
    targets |= {family for _, family in ModelSyncRules._MODEL_FAMILY_PATTERNS}
    assert targets <= ModelSyncRules.MODEL_FAMILIES, sorted(targets - ModelSyncRules.MODEL_FAMILIES)


def test_every_exported_entry_has_a_known_model_family(exported_models):
    for key, entry in exported_models.items():
        family = entry.get("model_family")
        assert family in ModelSyncRules.MODEL_FAMILIES, f"{key}: model_family {family!r}"


def test_exported_model_family_matches_the_resolver(exported_models):
    for key, entry in exported_models.items():
        assert entry["model_family"] == ModelSyncRules.resolve_model_family(key, entry["provider"]), key


def test_model_family_is_top_level_only(exported_models):
    for key, entry in exported_models.items():
        assert "model_family" not in entry["raw_data"], key


@pytest.mark.parametrize("key, provider, family", [
    ("typesafe/jev-1.14.0", "typesafe", "typesafe"),
    ("typesafe/articulm-d3-mini", "typesafe", "articulm"),
    ("volcengine/doubao-seedance-2-0", "volcengine", "seed"),
    ("byteplus/seedream-4-5", "byteplus", "seed"),
    ("byteplus/dola-seedream-5-5", "byteplus", "seed"),
    ("new-api/doubao-seedance-2-0", "new-api", "seed"),
    ("dashscope/qwen3.8-max", "dashscope", "qwen"),
    ("zai/glm-5", "zai", "glm"),
    ("bigmodel/glm-5", "bigmodel", "glm"),
    ("gpt-5", "openai", "openai"),
])
def test_model_family_examples(key, provider, family):
    assert ModelSyncRules.resolve_model_family(key, provider) == family


@pytest.mark.parametrize("key, provider", [
    # Third-party models on multi-brand hosts must get an explicit pattern;
    # there is no fallback to the host's brand.
    ("volcengine/deepseek-v4-1-flash-261017", "volcengine"),
    ("dashscope/glm-5", "dashscope"),
    ("typesafe/some-new-model", "typesafe"),
    ("byteplus/seed-2-0-lite-260428", "byteplus"),
])
def test_unmatched_key_on_a_multi_family_host_does_not_resolve(key, provider):
    assert ModelSyncRules.resolve_model_family(key, provider) is None
