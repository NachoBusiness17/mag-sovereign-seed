"""free_tier — the registry for ALL our free compute surfaces (2026-08-25).

Operator: "its kinda the same problem with our free tier and everything." Same as the
offerings registry: every lane/provider/account is its own being (own quota, own admission
codes, own speed, own failure mode) and they don't map. This is THE MAP: which free surfaces
exist, which are alive RIGHT NOW (key present, not quota-exhausted, not dying), what each is
best for, and how to route intent to the best body — grounded in real lane telemetry
(fuel_feed PROFILE), not a fixed list.

Status reads real bytes: providers.yaml (key env presence), the lane profile (ok-rate +
failure reasons), and the live lane list. route() skips dead/dying/exhausted lanes and picks
by intent: fast -> groq (cerebras dormant-gated via providers.yaml, B2-133); strong -> a1;
cache-mined cheap -> z_ai flash; reasoning -> ox (while it lives); local -> ollama.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


def _env() -> None:
    try:
        from models.env_load import load_dotenv
        load_dotenv()
    except Exception:  # noqa: BLE001
        pass


def _lane_profile() -> dict[str, dict[str, Any]]:
    """Real telemetry from fuel_feed's per-lane reliability ledger."""
    try:
        from mag import fuel_feed as f
        p = f.profile()
        return {k: v for k, v in (p.get("lanes") or {}).items()}
    except Exception:  # noqa: BLE001
        return {}


def _suspended_lanes() -> set[str]:
    """Lanes currently tripped by mag.lane_breaker (state/lane_breaker.json)."""
    try:
        from mag import lane_breaker as lb
        st = lb._load()
        return set((st.get("suspended") or {}).keys())
    except Exception:  # noqa: BLE001
        return set()


def _key_present(env_names: list[str]) -> bool:
    for n in env_names:
        if os.environ.get(n, "").strip():
            return True
    return False


# ── THE FREE BODIES (verified 2026-11-29 across official docs + Reddit/HN/GitHub hubs) ──
FREE_SURFACES: list[dict[str, Any]] = [
    {"id": "z_ai3", "base": "https://api.z.ai/api/coding/paas/v4",
     "models": ["glm-5.3-flash"], "keys": ["ZAI_API_KEY_Lite"],
     "tier": "T2", "kind": "cache_mining", "speed": "medium", "strength": "medium",
     "cap_shape": "rpd", "trains_on_data": False,
     "best_for": ["cache_mined_self", "cheap_bulk", "daily_agentic"],
     "note": "Lite API (GLM Coding Lite V3 yearly) — PINNED glm-5.3-flash "
             "(pace-guarded 1400/day by mag/lite_guard.py). Explicit calls only."},
    {"id": "zai_free", "base": "https://api.z.ai/api/paas/v4",
     "models": ["glm-4.7-flash", "glm-4.5-flash", "glm-4.6v-flash"],
     "keys": ["ZAI_FREE_API_KEY", "ZAI_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "concurrency", "trains_on_data": False,
     "best_for": ["cheap_bulk", "long_context", "vision"],
     "note": "Permanently $0 GLM Flash models (200K ctx, 1 concurrent req, no card, no training)."},
    {"id": "groq", "base": "https://api.groq.com/openai/v1",
     "models": ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"],
     "keys": ["GROQ_API_KEY"], "tier": "T2", "kind": "fast",
     "speed": "fast", "strength": "medium", "cap_shape": "tpd", "trains_on_data": False,
     "best_for": ["fast_bulk", "cheap_bulk", "speech"],
     "note": "30 RPM / 1K RPD / 200K TPD per model (131K ctx) + Whisper; no card, no training."},
    {"id": "sambanova", "base": "https://api.sambanova.ai/v1",
     "models": ["gpt-oss-120b", "DeepSeek-V3.1", "gemma-4-31B-it", "Meta-Llama-3.3-70B-Instruct"],
     "keys": ["SAMBANOVA_API_KEY"], "tier": "T2", "kind": "strong",
     "speed": "fast", "strength": "high", "cap_shape": "rpd_low_tpd_high", "trains_on_data": False,
     "best_for": ["long_context", "strong_bulk", "research"],
     "note": "20 RPM / 20 RPD / 200K TPD per model (~30M tok/mo across 5 models); best for big-prompt calls."},
    {"id": "cloudflare", "base": "https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/v1",
     "models": ["@cf/openai/gpt-oss-120b", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"],
     "keys": ["CLOUDFLARE_API_TOKEN"], "tier": "T2", "kind": "bulk",
     "speed": "fast", "strength": "medium", "cap_shape": "neurons", "trains_on_data": False,
     "best_for": ["cheap_bulk", "fast_bulk", "speech", "embeddings"],
     "note": "10,000 Neurons/day renewing (~375K input tok/day on gpt-oss-120b, 128K ctx) + Whisper; no card, commercial OK."},
    {"id": "requesty", "base": "https://router.requesty.ai/v1",
     "models": ["coding/auto"], "keys": ["REQUESTY_API_KEY"],
     "tier": "T2", "kind": "aggregator", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["strong_bulk", "research", "long_context", "coding"],
     "note": "200 RPD / 20 RPM on free models (4x unfunded OpenRouter), no card, no expiry, built-in 429 failover."},
    {"id": "vercel_gateway", "base": "https://ai-gateway.vercel.sh/v1",
     "models": ["openai/gpt-oss-20b"], "keys": ["AI_GATEWAY_API_KEY", "VERCEL_AI_GATEWAY_API_KEY"],
     "tier": "T2", "kind": "frontier", "speed": "medium", "strength": "frontier",
     "cap_shape": "monthly_usd", "trains_on_data": "upstream",
     "best_for": ["frontier_coding", "escalation", "research"],
     "note": "$5/month renewing credit across 400+ models (0% markup); keep team strictly $0 (buying credits ends free grant)."},
    {"id": "gemini", "base": "https://generativelanguage.googleapis.com/v1beta/openai",
     "models": ["gemini-3.8-flash", "gemini-2.5-flash", "gemini-2.5-flash-lite"],
     "keys": ["GEMINI_API_KEY", "GOOGLE_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "fast", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": True,
     "best_for": ["long_context", "research", "vision"],
     "note": "1M context free tier (AI Studio); WARNING: trains on data outside EEA/CH/UK — skipped when private=True."},
    {"id": "ovhcloud", "base": "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1",
     "models": ["gpt-oss-20b", "qwen3.8-27b", "gemma-4-26b-a4b"], "keys": [],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "rpm", "trains_on_data": False,
     "best_for": ["no_key", "cheap_bulk", "eu_sovereign"],
     "note": "EU/France AI Endpoints: anonymous no-key tier at 2 RPM/IP/model (optional OVHCLOUD_API_KEY)."},
    {"id": "kilo", "base": "https://ai-gateway.kilo.ai/api/v1",
     "models": ["kilo-auto/free", "nvidia/nemotron-3.5-lightning:free", "nvidia/nemotron-3-ultra-550b-a55b:free"],
     "keys": [], "tier": "T2", "kind": "aggregator", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["no_key", "strong_bulk", "coding", "long_context"],
     "note": "200 req/hr per IP (~4,800 RPD) anonymous/no-card on default free models (optional KILO_API_KEY)."},
    {"id": "llm7", "base": "https://api.llm7.io/v1",
     "models": ["glm-5.3-flash", "deepseek-v4-pro", "DeepSeek-V4-Flash-0731"], "keys": [],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["no_key", "cheap_bulk", "research"],
     "note": "Keyless OpenAI-compatible endpoint (~60 RPM / 250 req/hr); always audit /v1/models first."},
    {"id": "meganova", "base": "https://api.meganova.ai/v1",
     "models": ["default-free"], "keys": ["MEGANOVA_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["cheap_bulk", "research"],
     "note": "Tier 1 (no card): 50 requests/day per model ongoing free quota."},
    {"id": "moondream", "base": "https://api.moondream.ai/v1",
     "models": ["moondream3"], "keys": ["MOONDREAM_API_KEY"],
     "tier": "T2", "kind": "vision", "speed": "fast", "strength": "high",
     "cap_shape": "monthly_usd", "trains_on_data": False,
     "best_for": ["vision", "ocr"],
     "note": "$5/month renewing free vision credits per workspace, no card."},
    {"id": "bytez", "base": "https://api.bytez.com/models/v2/openai/v1",
     "models": ["open-models"], "keys": ["BYTEZ_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "monthly_usd", "trains_on_data": "upstream",
     "best_for": ["cheap_bulk", "research"],
     "note": "$1 renewing credit every 4 weeks on open models, OpenAI-compatible."},
    {"id": "moark", "base": "https://api.moark.com/v1",
     "models": ["model-square"], "keys": ["MOARK_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["cheap_bulk"],
     "note": "Gitee AI Model Square: 100 free serverless API calls/day."},
    {"id": "plamo", "base": "https://api.platform.preferredai.jp/v1",
     "models": ["plamo-3.1-prime", "plamo-3.0-prime"], "keys": ["PLAMO_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["strong_bulk", "research"],
     "note": "Preferred Networks (JP): 0 yen/token ongoing free plan for PLaMo 3.0/3.1 Prime."},
    {"id": "sealion", "base": "https://api.sea-lion.ai/v1",
     "models": ["aisingapore/Qwen-SEA-LION-v4.5-27B-Instruct", "aisingapore/Llama-SEA-LION-v3.5-70B-Reasoning"],
     "keys": ["SEALION_API_KEY"], "tier": "T2", "kind": "bulk",
     "speed": "medium", "strength": "high", "cap_shape": "rpm", "trains_on_data": "upstream",
     "best_for": ["research", "cheap_bulk"],
     "note": "AI Singapore: 10 RPM ongoing free tier (eval-only)."},
    {"id": "typhoon", "base": "https://api.opentyphoon.ai/v1",
     "models": ["typhoon-v2.5-30b-a3b-instruct"], "keys": ["TYPHOON_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "rpm", "trains_on_data": "upstream",
     "best_for": ["cheap_bulk", "research"],
     "note": "SCB 10X research showcase API: all Typhoon models at $0."},
    {"id": "cohere", "base": "https://api.cohere.ai/compatibility/v1",
     "models": ["command-a-03-2025", "command-r-plus"], "keys": ["COHERE_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": False,
     "best_for": ["research", "embeddings", "rerank"],
     "note": "Trial key (no card): 20 RPM / 1,000 calls/month chat + embed + rerank (eval-only)."},
    {"id": "orcarouter", "base": "https://api.orcarouter.ai/v1",
     "models": ["glm-5.3-flash", "deepseek-v4.1-flash"], "keys": ["ORCAROUTER_API_KEY"],
     "tier": "T2", "kind": "aggregator", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["strong_bulk", "research", "long_context"],
     "note": "No-card free tier across 200+ models (GLM 5.3 Flash, DeepSeek V4.1 Flash, 0% markup)."},
    {"id": "inferbase", "base": "https://api.inferbase.ai/v1",
     "models": ["gpt-oss-120b", "deepseek-v4-flash"], "keys": ["INFERBASE_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "fast", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["fast_bulk", "long_context"],
     "note": "Serverless open-model router with free tier (GPT-OSS 120B, DeepSeek V4 Flash)."},
    {"id": "axforge", "base": "https://api.axforge.ai/v1",
     "models": ["qwen3.8-27b"], "keys": ["AXFORGE_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "high",
     "cap_shape": "tpd", "trains_on_data": "upstream",
     "best_for": ["long_context", "vision", "cheap_bulk"],
     "note": "OpenAI-compatible free tier: qwen3.8-27b (262K ctx, text+vision)."},
    {"id": "synap", "base": "https://synap402.com/v1",
     "models": ["qwen3-coder-30b"], "keys": ["SYNAP_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "fast", "strength": "high",
     "cap_shape": "tpd", "trains_on_data": False,
     "best_for": ["coding", "cheap_bulk"],
     "note": "Synap by Linkrra (no card): qwen3-coder-30b, 100K tok/50 RPD first 7d then 50K tok/10 RPD."},
    {"id": "experiential", "base": "https://api.experientiallabs.ai/v1",
     "models": ["deepseek-v4.1-flash", "gpt-6-luna"], "keys": ["EXPERIENTIAL_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "fast", "strength": "frontier",
     "cap_shape": "tpd", "trains_on_data": False,
     "best_for": ["strong_bulk", "long_context", "coding", "research"],
     "note": "1M tokens/day ongoing free plan shared across GPT-6 Luna & DeepSeek V4.1 Flash."},
    {"id": "regolo", "base": "https://api.regolo.ai/v1",
     "models": ["Llama-3.3-70B-Instruct", "Qwen3-32B"], "keys": ["REGOLO_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "fast", "strength": "high",
     "cap_shape": "tpd", "trains_on_data": False,
     "best_for": ["strong_bulk", "long_context", "research"],
     "note": "30-day no-card trial: 1M tokens/day across Core chat models (EU/Italy)."},
    {"id": "nscale", "base": "https://inference.api.nscale.com/v1",
     "models": ["zai-org/GLM-5.3", "Qwen/Qwen3.8-27B"], "keys": ["nscale_API_KEY", "NSCALE_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "fast", "strength": "high",
     "cap_shape": "one_time", "trains_on_data": False,
     "best_for": ["strong_bulk", "coding", "research"],
     "note": "$5 no-card serverless inference credit on open-weight models (GLM 5.3, Qwen3.8)."},
    {"id": "gonka", "base": "https://proxy.gonkabroker.com/v1",
     "models": ["deepseek-v4-flash"], "keys": ["GONKA_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "high",
     "cap_shape": "tpd", "trains_on_data": False,
     "best_for": ["cheap_bulk", "long_context"],
     "note": "~1M tokens/month permanent renewing free tier, no card (phone check), up to 400K ctx."},
    {"id": "aionlabs", "base": "https://api.aionlabs.ai/v1",
     "models": ["aion-3.5-mini", "aion-2.0"], "keys": ["AIONLABS_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "tpd", "trains_on_data": False,
     "best_for": ["cheap_bulk"],
     "note": "Daily free credit allowance (~20K tok/day), no card, 128K ctx."},
    {"id": "plugsky", "base": "https://api.plugsky.com/v1",
     "models": ["plugsky-micro", "plugsky-lite"], "keys": ["PLUGSKY_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "fast", "strength": "medium",
     "cap_shape": "rpd", "trains_on_data": False,
     "best_for": ["cheap_bulk", "fast_bulk"],
     "note": "30 RPM / 100 RPD / 50K TPD, no card, no training, 2 API keys."},
    {"id": "agnes", "base": "https://apihub.agnes-ai.com/v1",
     "models": ["agnes-3.0-flash", "agnes-2.5-flash"], "keys": ["AGNES_API_KEY"],
     "tier": "T2", "kind": "bulk", "speed": "medium", "strength": "medium",
     "cap_shape": "rpm", "trains_on_data": "upstream",
     "best_for": ["cheap_bulk", "long_context"],
     "note": "Email signup, ~30 RPM, 256K ctx."},
    {"id": "modelscope", "base": "https://api-inference.modelscope.cn/v1",
     "models": ["Qwen/Qwen3-32B", "deepseek-ai/DeepSeek-V4.1-Flash"], "keys": ["MODELSCOPE_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["research", "strong_bulk"],
     "note": "200-250 Magicubes/day (~100-500 calls/day), eval-only; requires Alibaba account."},
    {"id": "cerebras", "base": "https://api.cerebras.ai/v1",
     "models": ["gpt-oss-120b"], "keys": ["CEREBAS_API_KEY"], "tier": "T2", "kind": "fast",
     "speed": "fast", "strength": "medium", "cap_shape": "trial", "trains_on_data": False,
     "best_for": ["fast_bulk"],
     "note": "Now card-gated $5 / 30-day trial (65K ctx free); kept dormant-gated via providers.yaml."},
    {"id": "nvidia", "base": "https://integrate.api.nvidia.com/v1",
     "models": ["z-ai/glm-5.3-flash", "deepseek-ai/deepseek-v4.1-flash"],
     "keys": ["NVIDIABuild", "NVIDIABuild2", "NVIDIABuild-Autogen-46"],
     "tier": "T2", "kind": "strong", "speed": "slow", "strength": "high",
     "cap_shape": "trial", "trains_on_data": True,
     "best_for": ["strong_bulk"],
     "note": "Free prototype tier (eval-only ToS §3.3); dormant-gated if exhausted."},
    {"id": "openrouter-a1", "base": "https://openrouter.ai/api/v1",
     "models": ["openrouter/free", "openrouter/auto"], "keys": ["OPENROUTER_API_KEY"],
     "tier": "T2", "kind": "strong", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["strong_bulk", "research", "long_context"],
     "note": "account 1, funded (1,000 RPD on :free + openrouter/free dynamic router)."},
    {"id": "openrouter-a2", "base": "https://openrouter.ai/api/v1",
     "models": ["openrouter/free", "openrouter/auto"], "keys": ["OPENROUTER_API_KEY_2"],
     "tier": "T2", "kind": "strong", "speed": "medium", "strength": "high",
     "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["strong_bulk", "long_context"],
     "note": "account 2, free tier (50 RPD on :free + openrouter/free); rotate with a1."},
    {"id": "voyage", "base": "https://api.voyageai.com/v1",
     "models": ["voyage-4"], "keys": ["VOYAGE_API_KEY"],
     "tier": "T2", "kind": "embeddings", "speed": "fast", "strength": "high",
     "cap_shape": "one_time", "trains_on_data": False,
     "best_for": ["embeddings", "rag"],
     "note": "200M free tokens one-time per eligible model; no card, no training."},
    {"id": "jina", "base": "https://api.jina.ai/v1",
     "models": ["jina-embeddings-v5-text-small"], "keys": ["JINA_API_KEY"],
     "tier": "T2", "kind": "embeddings", "speed": "fast", "strength": "medium",
     "cap_shape": "one_time", "trains_on_data": False,
     "best_for": ["embeddings", "rerank", "rag"],
     "note": "10M free tokens per key (500 RPM / 1M TPM); OpenAI-compatible embeddings + rerank."},
    {"id": "deepgram", "base": "https://api.deepgram.com/v1",
     "models": ["nova-3"], "keys": ["DEEPGRAM_API_KEY"],
     "tier": "T2", "kind": "speech", "speed": "fast", "strength": "high",
     "cap_shape": "one_time", "trains_on_data": False,
     "best_for": ["speech", "stt", "tts"],
     "note": "$200 no-card signup credit for STT/TTS (pair with AssemblyAI $50 credit)."},
    {"id": "modal_gpu", "base": "https://modal.com",
     "models": ["custom-vllm", "lora-batch"], "keys": ["MODAL_TOKEN_ID"],
     "tier": "T2", "kind": "gpu_compute", "speed": "medium", "strength": "frontier",
     "cap_shape": "monthly_usd", "trains_on_data": False,
     "best_for": ["gpu", "train", "batch_eval", "lora"],
     "note": "$30/month renewing serverless GPU credit, no card (L4 ~$0.80/hr, H100 ~$3.95/hr) + 1 TiB egress."},
    {"id": "lightning_gpu", "base": "https://lightning.ai",
     "models": ["t4-studio", "a10-studio"], "keys": ["LIGHTNING_API_KEY"],
     "tier": "T2", "kind": "gpu_compute", "speed": "medium", "strength": "high",
     "cap_shape": "monthly_usd", "trains_on_data": False,
     "best_for": ["gpu", "train", "lora", "ssh_studio"],
     "note": "22-80 free GPU hours/month (T4/A10) in persistent SSH/VS Code Studio, phone check, no card."},
    {"id": "ollama", "base": "http://127.0.0.1:11434/v1",
     "models": [], "keys": [], "tier": "T1", "kind": "local", "speed": "local",
     "strength": "low", "cap_shape": "local", "trains_on_data": False,
     "best_for": ["local", "private", "no_key"], "note": "local gemma4/qwen; $0, private."},
    {"id": "coding_plan", "base": "https://api.z.ai/api/coding/paas/v4",
     "models": ["glm-5.3", "glm-5-turbo", "glm-4.7"], "keys": ["ZAI_API_KEY"],
     "tier": "T2", "kind": "frontier", "speed": "medium", "strength": "frontier",
     "cap_shape": "rpd", "trains_on_data": False,
     "best_for": ["frontier_coding", "deep_work"], "note": "Lite 2k/5h; dedicated quota; cheap+cache-hit."},
    {"id": "grok_free", "models": [], "keys": [], "tier": "T2", "kind": "frontier",
     "speed": "slow", "strength": "frontier", "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["escalation", "frontier"],
     "note": "CLI harness (proven transport); subscription seat, $0."},
    {"id": "nous", "base": "https://inference-api.nousresearch.com/v1",
     "models": ["z-ai/glm-5.3-prime", "qwen/qwen3.8-max-prime", "fireworks/ember-1"],
     "keys": ["HERMES_API_KEY_1", "HERMES_API_KEY_2"], "tier": "T2", "kind": "aggregator",
     "speed": "medium", "strength": "high", "cap_shape": "rpd", "trains_on_data": "upstream",
     "best_for": ["strong_bulk", "research"],
     "note": "inference-api.nousresearch.com/v1 (~40 models). Static keys wired."},
]

# Machine-readable daily-verified free-tier drift feeds (Law #2: audit before trusting)
DRIFT_FEEDS: list[str] = [
    "https://raw.githubusercontent.com/pacocartones/free-llm-api-hub/main/data/providers.json",
    "https://raw.githubusercontent.com/open-free-llm-api/awesome-freellm-apis/main/status.json",
    "https://plugsky.com/free-llm-api",
]

# B2-133 DORMANT GATE (2026-09-26): a surface whose provider is declared dormant in
# configs/providers.yaml is not a free body (mag/doctor.py:607: dormant is a declared
# state). B2-36 set cerebras dormant (card-gated 30-day trial, chat 402 no-credit); the
# same gate catches nvidia (dormant per B2-61, 410 EOL). Operator GO flips the flag and
# the surface returns, no code edit.
# Receipt: watch/inbox/burn_wave_20260926/B2_133_cerebras_purge_20260926.md
from mag.dormant import dormant_ids as _dormant_provider_ids

FREE_SURFACES = [s for s in FREE_SURFACES if s["id"] not in _dormant_provider_ids()]


def status() -> dict[str, Any]:
    """Who's alive right now: key present + not dead/suspended, with real lane telemetry folded in."""
    _env()
    profile = _lane_profile()
    suspended = _suspended_lanes()
    rows = {}
    for s in FREE_SURFACES:
        key_ok = _key_present(s.get("keys", [])) if s.get("keys") else True
        tele = profile.get(s["id"], {})
        ok_rate = None
        fails = []
        if tele:
            calls = int(tele.get("calls", 0))
            ok = int(tele.get("ok", 0))
            ok_rate = round(ok / calls, 3) if calls else None
            fails = [e for e in (tele.get("errors") or [])][:2]
        rows[s["id"]] = {
            "key_present": key_ok,
            "suspended": s["id"] in suspended,
            "kind": s.get("kind"),
            "cap_shape": s.get("cap_shape"),
            "trains_on_data": s.get("trains_on_data"),
            "speed": s.get("speed"),
            "strength": s.get("strength"),
            "ok_rate": ok_rate,
            "fail_hints": fails,
            "best_for": s.get("best_for", []),
        }
    return {"ok": True, "schema": "free_tier.v2", "n_surfaces": len(FREE_SURFACES), "surfaces": rows}


def route(intent: str, est_tokens: int = 0, private: bool = False) -> list[str]:
    """Best free surface(s) for an intent, SKIPPING dead/dying/suspended bodies.

    - est_tokens: routes short prompts (<=500 tok) toward high-RPD/Neuron lanes (Groq/Cloudflare)
      and large prompts (>=4000 tok) toward token-generous/request-capped lanes (SambaNova/Requesty/OpenRouter).
    - private: excludes surfaces that train on free-tier data (e.g., Gemini AI Studio outside EEA/CH/UK).
    """
    _env()
    profile = _lane_profile()
    suspended = _suspended_lanes()
    intent = (intent or "").lower()
    alive = []
    for s in FREE_SURFACES:
        if s["id"] in suspended:
            continue  # tripped by lane_breaker
        if private and s.get("trains_on_data") is True:
            continue  # never leak private data to training-on-free lanes
        if s.get("keys") and not _key_present(s.get("keys", [])):
            continue  # no key -> not alive
        tele = profile.get(s["id"], {})
        calls = int(tele.get("calls", 0))
        ok = int(tele.get("ok", 0))
        if calls >= 5 and ok / calls < 0.5:
            continue  # dying/exhausted (real telemetry)
        alive.append(s)

    def _ok(s: dict) -> float:
        tele = profile.get(s["id"], {})
        calls = int(tele.get("calls", 0))
        if not calls:
            return 0.85  # exploration prior so newly wired free lanes get probed instead of starved
        return int(tele.get("ok", 0)) / calls

    def _cap_bonus(s: dict) -> int:
        """Lower is better: match prompt size to the binding cap shape."""
        shape = s.get("cap_shape", "")
        if est_tokens >= 4000:
            return 0 if shape in ("rpd_low_tpd_high", "rpd", "concurrency", "monthly_usd") else 1
        if 0 < est_tokens <= 500:
            return 0 if shape in ("tpd", "neurons", "rpd", "rpm", "local") else 1
        return 0

    def pick(ordered_kinds: tuple[str, ...], n: int = 2) -> list[str]:
        """Order by KIND first, then cap-shape fit, then reliability within kind."""
        def key(s: dict):
            kind = s["kind"]
            idx = ordered_kinds.index(kind) if kind in ordered_kinds else len(ordered_kinds)
            return (idx, _cap_bonus(s), -_ok(s), s["id"])
        ordered = sorted(alive, key=key)
        return [s["id"] for s in ordered[:n]]

    if any(k in intent for k in ("embed", "rag", "rerank")):
        return pick(("embeddings", "bulk"))
    if any(k in intent for k in ("vision", "ocr", "image")):
        return pick(("vision", "strong", "bulk"))
    if any(k in intent for k in ("speech", "stt", "tts", "audio", "voice")):
        return pick(("speech", "fast", "bulk"))
    if any(k in intent for k in ("gpu", "train", "lora", "batch_eval")):
        return pick(("gpu_compute",), n=1)
    if any(k in intent for k in ("fast", "speed")):
        return pick(("fast", "bulk"))
    if any(k in intent for k in ("reason", "deep", "frontier")):
        return pick(("frontier", "strong", "aggregator"), n=2)
    if any(k in intent for k in ("cache", "cheap", "daily", "bulk", "agentic")):
        return pick(("cache_mining", "bulk", "fast", "aggregator"), n=2)
    if any(k in intent for k in ("code", "coding", "build")):
        return pick(("frontier", "aggregator", "strong", "cache_mining"), n=2)
    if any(k in intent for k in ("local", "private")):
        return pick(("local", "bulk"))
    return pick(("cache_mining", "fast", "strong", "aggregator", "bulk"), n=2)


def drift_audit(timeout: int = 15) -> dict[str, Any]:
    """Fetch live DRIFT_FEEDS[0] (free-llm-api-hub) and return unwired OpenAI-compat free providers."""
    import urllib.request
    from urllib.parse import urlsplit

    wired_hosts = {urlsplit(s["base"]).hostname for s in FREE_SURFACES if s.get("base")}
    feed_url = DRIFT_FEEDS[0]
    try:
        with urllib.request.urlopen(feed_url, timeout=timeout) as r:
            raw = json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "feed": feed_url, "error": f"{type(e).__name__}: {e}"}
    provs = raw.get("providers", raw) if isinstance(raw, dict) else raw
    candidates = []
    for p in provs:
        bu = p.get("openai_base_url") or p.get("base_url") or ""
        host = urlsplit(bu).hostname if bu else None
        if not bu or host in wired_hosts:
            continue
        if p.get("category") == "ongoing" or p.get("card_required") is False:
            candidates.append({
                "name": p.get("name"),
                "category": p.get("category"),
                "card_required": p.get("card_required"),
                "base": bu,
                "free_tier": (p.get("free_tier") or "")[:120],
            })
    return {
        "ok": True,
        "schema": "free_tier_drift.v1",
        "feed": feed_url,
        "feed_total": len(provs),
        "wired_surfaces": len(FREE_SURFACES),
        "unwired_candidates": len(candidates),
        "candidates": candidates,
    }


if __name__ == "__main__":
    import sys
    arg = sys.argv[1] if len(sys.argv) > 1 else "status"
    if arg == "status":
        print(json.dumps(status(), indent=2, ensure_ascii=False))
    elif arg == "drift":
        print(json.dumps(drift_audit(), indent=2, ensure_ascii=False))
    else:
        print(json.dumps({"intent": arg, "surfaces": route(arg)}, indent=2))
