"""overnight_steal — zero-babysitting overnight steal-lane runner (2026-11).

Runs on $0 free compute across all live lanes in mag/research_fanout.py + mag/free_tier.py:
  1. Loads .env (repo root, cwd, or estate hermes .env) + os.environ (never logs values).
  2. Runs free_tier.drift_audit() against live verified provider catalogs.
  3. Probes every configured lane (keyed + keyless), trips mag.lane_breaker on dead/429 lanes,
     and keeps only verified-alive lanes.
  4. Executes the steal/research battery round-robin across the verified-alive pool,
     writing per-item receipts to state/overnight_steal_receipts.jsonl and a morning
     brief to state/overnight_steal_latest.json.

CLI:
  python -m mag.overnight_steal              # probe + drift + full overnight fan-out
  python -m mag.overnight_steal --probe-only # probe + drift only (fast dry check)
  python -m mag.overnight_steal --limit 10   # cap number of battery prompts
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "mag"))

STATE_DIR = ROOT / "state"
RECEIPTS_FILE = STATE_DIR / "overnight_steal_receipts.jsonl"
SUMMARY_FILE = STATE_DIR / "overnight_steal_latest.json"

STEAL_BATTERY: list[tuple[str, str, str]] = [
    ("S01", "router-steal", "Compare per-provider 429 rate-limit handling (daily UTC reset vs RPM vs concurrency) in open-source LLM gateways (Bifrost, LiteLLM, Free-LLM Router). Give exact Python data structures and headers to inspect."),
    ("S02", "router-steal", "What is the cleanest zero-dependency Python pattern to auto-sync OpenAI-compatible free model catalogs daily without breaking pinned model IDs or crashing when a model disappears?"),
    ("S03", "daemon-steal", "How do lightweight local agent daemons achieve 0% idle CPU while still running scheduled probes, watching queues, and healing crashed workers on Windows and Linux?"),
    ("S04", "receipt-fold", "Design a deterministic MapReduce consumption-fold pipeline that compresses 500 JSON/Markdown agent receipts into <=20 high-signal decision cards with falsifiers and provenance hashes."),
    ("S05", "free-gpu", "Give a concrete Modal Starter ($30/mo free) + Lightning AI (free GPU hrs) workflow for running periodic QLoRA fine-tunes and batch evals with automatic scale-to-zero and cost-cap guards."),
    ("S06", "guard-audit", "On Windows Python subprocess/Popen calls, list every spawn site pattern that leaks console windows and show how a single monkeypatch/wrapper (install_no_window_defaults) eliminates CREATE_NO_WINDOW regressions permanently."),
    ("S07", "verkle-health", "What invariants should a lightweight append-only JSONL hash-chain verifier check on every boot to detect stale tip bookmarks vs true corruption without rewriting history?"),
    ("S08", "voice-party", "Give a minimal headless Python bot architecture for Mumble/Murmur that streams agent status alerts and accepts voice commands using free Deepgram/Cloudflare Whisper STT."),
]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _load_env() -> dict[str, str]:
    env = dict(os.environ)
    candidates = [
        ROOT / ".env",
        Path.cwd() / ".env",
        Path.home() / "AppData" / "Local" / "hermes" / ".env",
    ]
    for p in candidates:
        if not p.is_file():
            continue
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("#") or "=" not in ln:
                continue
            k, v = ln.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and v and k not in env:
                env[k] = v
                os.environ[k] = v
    return env


def run_overnight(probe_only: bool = False, limit: int = 0, workers: int = 6, timeout: int = 60) -> dict[str, Any]:
    from mag import free_tier, lane_breaker, research_fanout

    t0 = time.time()
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    env = _load_env()

    # 1. Live drift audit against verified provider catalog
    drift = free_tier.drift_audit(timeout=15)

    # 2. Probe all configured lanes (keyed + keyless), skip NO_KEY quietly
    probed_live: list[tuple[dict[str, str], str]] = []
    probe_rows: list[dict[str, Any]] = []
    for lane in research_fanout.LANES:
        resolved, key = research_fanout._resolve_lane(lane, env)
        if resolved is None:
            continue
        r = research_fanout.call_lane(resolved, "Reply with exactly: READY", key, timeout=25, max_tokens=64)
        ok = bool(r.get("ok"))
        probe_rows.append({
            "lane": resolved["id"],
            "model": resolved["model"],
            "ok": ok,
            "error": r.get("error"),
            "latency_ms": r.get("latency_ms"),
        })
        if ok:
            probed_live.append((resolved, key))
        else:
            # Trip lane_breaker on failing probed lanes so routers skip them until cleared
            try:
                lane_breaker.check(1.0, resolved["id"], note="overnight baseline")
                lane_breaker.check(0.0, resolved["id"], note=str(r.get("error") or "probe_fail"))
            except Exception:
                pass

    # 3. Fan-out steal battery across verified-alive lanes
    results: list[dict[str, Any]] = []
    if not probe_only and probed_live:
        battery = STEAL_BATTERY[:limit] if limit > 0 else STEAL_BATTERY
        with ThreadPoolExecutor(max_workers=max(1, min(workers, len(probed_live)))) as ex:
            futs = {}
            for idx, (qid, theme, q) in enumerate(battery):
                lane, key = probed_live[idx % len(probed_live)]
                futs[ex.submit(research_fanout.call_lane, lane, q, key, timeout)] = (qid, theme, q, lane)
            with RECEIPTS_FILE.open("a", encoding="utf-8") as fh:
                for f, (qid, theme, q, lane) in futs.items():
                    try:
                        rec = f.result()
                    except Exception as e:
                        rec = {"ok": False, "error": f"worker:{e}", "lane": lane["id"], "model": lane["model"]}
                    rec.update({"qid": qid, "theme": theme, "question": q, "run_ts": _now()})
                    results.append(rec)
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    ok_calls = sum(1 for r in results if r.get("ok"))
    summary = {
        "ok": True,
        "schema": "overnight_steal.v1",
        "ts": _now(),
        "elapsed_s": round(time.time() - t0, 2),
        "drift_ok": bool(drift.get("ok")),
        "wired_surfaces": len(free_tier.FREE_SURFACES),
        "drift_unwired_candidates": drift.get("unwired_candidates"),
        "probed_count": len(probe_rows),
        "live_lanes": [r["lane"] for r in probe_rows if r["ok"]],
        "failed_lanes": [{k: r[k] for k in ("lane", "error")} for r in probe_rows if not r["ok"]],
        "battery_dispatched": len(results),
        "battery_ok": ok_calls,
        "receipts_path": str(RECEIPTS_FILE),
    }
    SUMMARY_FILE.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(prog="overnight_steal")
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=60)
    args = ap.parse_args()
    res = run_overnight(probe_only=args.probe_only, limit=args.limit,
                        workers=args.workers, timeout=args.timeout)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
