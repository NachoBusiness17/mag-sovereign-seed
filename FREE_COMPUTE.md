# FREE COMPUTE — how to get real AI power for $0 (2026-11 edition)

The live system this seed came from runs on free compute by design, not as a
hobby trick but as its founding economics: the answer to "can we afford it?" is
a free lane. This guide is that doctrine, updated **2026-11-29** from primary
provider docs, Reddit (`r/openclaw`, `r/LocalLLaMA`), Hacker News, and
continuously verified community trackers.

## The three laws (the durable part; providers come and go)

1. **The pool beats the model.** No single free provider is reliable forever.
   Five free accounts at five providers is more compute, more uptime, and more
   model variety than one paid subscription. Route by **cap shape** (short
   prompts to high-RPD / Neuron lanes; long prompts to high-TPD / request-capped
   lanes; embeddings to dedicated embedding pools).
2. **Audit a lane before you trust it.** Before each work session, fetch the
   provider's live model list or diff against a continuously verified feed
   (`https://raw.githubusercontent.com/pacocartones/free-llm-api-hub/main/data/providers.json`
   or `https://plugsky.com/free-llm-api`). Free catalogs change with no notice.
3. **Keys live in one file, and that file never travels.** Make a plain text
   file named `.env` in the project folder, one `NAME=key` per line, and never
   zip it, paste it, or screenshot it.

## Level 1 — your own machine (no account, private, forever free)

**Ollama** (ollama.com) runs open models locally on Windows, Mac, or Linux.

- Install it, then: `ollama pull qwen3:1.7b` (or `gemma3:1b` on modest hardware).
- The trap: Ollama often defaults to 4K–8K context while agent tools ask for
  32K–64K, silently truncating prompts. Set `PARAMETER num_ctx 32768` explicitly.

## Level 2 — renewing $0 API lanes (verified Nov 2026, no credit card)

| Provider | Env Key | Free Allowance | Best Role / Gotcha |
|---|---|---|---|
| **Groq** (`api.groq.com/openai/v1`) | `GROQ_API_KEY` | `30 RPM / 1K RPD / 200K TPD` per model (`gpt-oss-120b`, `gpt-oss-20b`, `qwen3.8-27b`, 131K ctx) + Whisper | Fast short-prompt bulk; no training; org-level cap |
| **SambaNova Cloud** (`api.sambanova.ai/v1`) | `SAMBANOVA_API_KEY` | `20 RPM / 20 RPD / 200K TPD` per model (~30M tok/mo across `gpt-oss-120b`, `DeepSeek-V3.1`, `gemma-4-31B-it`, `Llama-3.3-70B`) | High-context synthesis (10K tok/req × 20); commercial OK |
| **Cloudflare Workers AI** (`api.cloudflare.com/.../ai/v1`) | `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` | `10,000 Neurons/day` (~375K input tok/day on `@cf/openai/gpt-oss-120b`, 128K ctx) + Whisper | Daily bulk + STT; no card, no training, commercial OK |
| **OpenRouter** (`openrouter.ai/api/v1`) | `OPENROUTER_API_KEY` | `20 RPM / 50 RPD` (`1,000 RPD` after $10 credit); use `openrouter/free` dynamic router | Avoids rotting `:free` slugs; upstream training varies |
| **Requesty** (`router.requesty.ai/v1`) | `REQUESTY_API_KEY` | `200 RPD / 20 RPM` on free models (4× unfunded OpenRouter), no expiry | Built-in 429 failover across Gemma / Nemotron / DeepSeek / Llama |
| **Vercel AI Gateway** (`ai-gateway.vercel.sh/v1`) | `AI_GATEWAY_API_KEY` | `$5/month` renewing credit across 400+ models (0% markup) + rotating free promos | Keep team strictly $0 (buying credits ends the $5 monthly grant) |
| **Z.ai** (`api.z.ai/api/paas/v4`) | `ZAI_FREE_API_KEY` | Permanently `$0` on `glm-4.7-flash` (200K ctx), `glm-4.5-flash`, `glm-4.6v-flash` | 1 concurrent request; no training |
| **Google AI Studio** (`generativelanguage.googleapis.com/v1beta/openai`) | `GEMINI_API_KEY` | Free Flash tier (`gemini-3.8-flash`, `gemini-2.5-flash`, 1M ctx) | **Trains on free-tier prompts outside EEA/CH/UK** — never send private data |
| **NVIDIA NIM** (`integrate.api.nvidia.com/v1`) | `NVIDIABuild` | Large open catalog for prototyping | Evaluation-only ToS (§3.3); limits are console-only |
| **Cohere** | `COHERE_API_KEY` | `1,000 calls/month` (`command-a`, embed, rerank) | Evaluation-only trial key |

## Level 3 — no-account / keyless & community lanes

- **Kilo AI Gateway** (`https://api.kilo.ai/api/gateway`): **no account, no card**, `200 req/hr per IP` (~4,800 RPD) on default free models (`kilo-auto/free`, `nvidia/nemotron-3.5-lightning:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`).
- **OVHcloud AI Endpoints** (`https://oai.endpoints.kepler.ai.cloud.ovh.net/v1`): EU/France data sovereignty, anonymous no-key tier at `2 RPM/IP/model` (`gpt-oss-20b`, `qwen3.8-27b`, `gemma-4-26b-a4b`).
- **LLM7** (`https://api.llm7.io/v1`): keyless OpenAI-compatible endpoint (~`60 RPM / 250 req/hr`; `glm-5.3-flash`, `deepseek-v4-pro`); always GET `/v1/models` first.
- **AI Horde** (volunteer GPU swarm): no card, no fixed cap (queue-based; kudos earn priority).
- **Additional renewing free APIs**: **Gonka Broker** (`proxy.gonkabroker.com/v1`, ~1M tok/mo, phone check), **Aion Labs** (`api.aionlabs.ai/v1`, ~20K tok/day), **Plugsky** (`api.plugsky.com/v1`, 100 RPD / 50K TPD, no training), **Agnes AI** (`apihub.agnes-ai.com/v1`, ~30 RPM, 256K ctx), **SEA-LION** (AI Singapore, `10 RPM` eval), **ModelScope** (`api-inference.modelscope.cn/v1`, 200–250 Magicubes/day, eval).
- **Self-hosted meta-routers**: `github:nejib1/Free-LLM` (`free-llm` local proxy on `:4000`, OpenAI + Anthropic + MCP, auto-syncs daily) and `tashfeenahmed/freellmapi`.
- **Daily-verified JSON feeds**: `pacocartones/free-llm-api-hub/main/data/providers.json`, `open-free-llm-api/awesome-freellm-apis/main/status.json`, and `https://plugsky.com/free-llm-api`.

## Level 4 — free serverless GPU, TPU, ARM VPS, embeddings, and speech

- **Modal (Starter)**: **`$30/month` renewing serverless GPU credit**, no card, per-second billing (`L4 ~$0.80/hr` ≈ 37.5 GPU-hrs/mo; `H100 ~$3.95/hr` ≈ 7.5 GPU-hrs/mo) + 1 TiB/mo egress — ideal for burst LoRA or batch evals.
- **Lightning AI Studio**: `22–80 free GPU hours/month` (T4/A10) in a persistent SSH / VS Code cloud environment (phone-verified, no card).
- **Kaggle + Google Colab**: up to `30 hrs/wk` Kaggle GPU + `15–30 hrs/wk` Colab T4 (non-sensitive batch runs).
- **Hugging Face ZeroGPU Spaces**: dynamic H200 slices (`70–141 GB VRAM`, ~5 min/day free).
- **Google TPU Research Cloud (TRC)**: free Cloud TPUs for open-source ML research (`sites.research.google/trc/`).
- **Oracle Cloud Always Free**: forever-free Ampere A1 ARM VM (24/7 host for lightweight CPU agents, Murmur, or vector stores).
- **Voyage AI (`voyage-4`)**: `200M` free embedding tokens (one-time, no card, no training).
- **Jina AI (`jina-embeddings-v5-text-small`)**: `10M` free tokens per key (`500 RPM / 1M TPM`, OpenAI-compatible embeddings + rerank).
- **Deepgram (`$200`) & AssemblyAI (`$50`)**: no-card signup credits for STT/TTS.

## Retired / No Longer Free (as of Nov 2026 — do not waste retries)

- **Mistral**: billing docs moved to pay-as-you-go API activation (2026-11-19).
- **Cerebras**: replaced ongoing free tier with card-gated `$5 / 30-day` trial (Oct 2026).
- **GitHub Models**: fully retired 2026-07-30.
- **Hugging Face Inference API**: free inference tier removed; pass-through billing only.
- **Google Cloud $300 trial**: stopped covering Vertex AI / Gemini platform on 2026-11-16.
- **Together AI / Fireworks / Perplexity / DeepSeek / xAI**: no standing free API tier.
- **Inception Mercury API**: shutting down 2026-12-28.

## The honest closing

Rate limits and free catalogs shift monthly, so treat the provider table as a
dated snapshot and `mag/free_tier.py` + `mag/lane_breaker.py` as the asset. If a
lane dies, trip the breaker, rotate, and keep moving.
