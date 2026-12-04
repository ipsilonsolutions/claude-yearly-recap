#!/usr/bin/env python3
"""What a year of Claude Code and Cowork usage would cost at API list prices.

Usage:
  python3 api_cost.py usage.json [--pricing ../references/pricing.json]

usage.json is the output of collect_usage.py. The result is a range:
  low  = cache writes whose duration is unknown are priced as 5-minute writes
  high = the same writes priced as 1-hour writes
Writes the logs mark as 5-minute or 1-hour are always priced at their own rate.

This is an estimate of API value, not what the person paid. Subscription plans
are priced differently. Chats in the Claude apps have no token data and are
not included.
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def norm(model):
    """claude-haiku-4-5-20251001 -> claude-haiku-4-5"""
    return re.sub(r"-\d{8}$", "", model or "")


def price_row(u, p):
    split_5m = u.get("cache_write_5m", 0)
    split_1h = u.get("cache_write_1h", 0)
    unknown = max(u.get("cache_write", 0) - split_5m - split_1h, 0)
    fixed = (u.get("input", 0) * p["input"] + u.get("output", 0) * p["output"] +
             u.get("cache_read", 0) * p["cache_read"] +
             split_5m * p["cache_write_5m"] + split_1h * p["cache_write_1h"])
    low = (fixed + unknown * p["cache_write_5m"]) / 1e6
    high = (fixed + unknown * p["cache_write_1h"]) / 1e6
    return low, high


def tokens(u):
    return u.get("input", 0) + u.get("output", 0) + u.get("cache_read", 0) + u.get("cache_write", 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("usage")
    ap.add_argument("--pricing", default=os.path.join(HERE, "..", "references", "pricing.json"))
    a = ap.parse_args()
    usage = json.load(open(a.usage))
    pricing = json.load(open(a.pricing))
    prices = pricing["models"]

    sources = {
        "claude_code_stats_cache": (usage.get("cli_stats_cache") or {}).get("model_usage") or {},
        "claude_code_transcripts": (usage.get("claude_code_tokens") or {}).get("by_model") or {},
        "desktop_agent_mode": ((usage.get("desktop_agent") or {}).get("tokens") or {}).get("by_model") or {},
    }
    out = {"prices_as_of": pricing["as_of"], "price_source": pricing["source"], "sources": {},
           "by_model": {}, "unpriced_models": {}}
    total_low = total_high = all_tokens = cache_reads = 0
    for name, rows in sources.items():
        s_low = s_high = s_tok = 0
        for model, u in rows.items():
            key = norm(model)
            t = tokens(u)
            if t == 0:
                continue
            if key not in prices:
                out["unpriced_models"][model] = t
                continue
            low, high = price_row(u, prices[key])
            s_low, s_high, s_tok = s_low + low, s_high + high, s_tok + t
            m = out["by_model"].setdefault(key, {"low": 0, "high": 0, "tokens": 0})
            m["low"] += low; m["high"] += high; m["tokens"] += t
            cache_reads += u.get("cache_read", 0)
        out["sources"][name] = {"low": round(s_low, 2), "high": round(s_high, 2), "tokens": s_tok}
        total_low, total_high, all_tokens = total_low + s_low, total_high + s_high, all_tokens + s_tok
    for m in out["by_model"].values():
        m["low"], m["high"] = round(m["low"], 2), round(m["high"], 2)
    out["by_model"] = dict(sorted(out["by_model"].items(), key=lambda kv: -kv[1]["high"]))
    out["total"] = {"low": round(total_low, 2), "high": round(total_high, 2),
                    "midpoint": round((total_low + total_high) / 2, 2), "tokens": all_tokens,
                    "cache_read_share": round(cache_reads / all_tokens, 3) if all_tokens else None}
    cc = usage.get("claude_code") or {}
    da = usage.get("desktop_agent") or {}
    prompts = (cc.get("prompts") or 0) + (da.get("prompts") or 0)
    if prompts:
        out["total"]["per_prompt_midpoint"] = round(out["total"]["midpoint"] / prompts, 2)
        out["total"]["prompts"] = prompts
    speed = {**((usage.get("claude_code_tokens") or {}).get("speed") or {})}
    if any(k != "standard" for k in speed):
        out["warning_fast_mode"] = ("Some replies ran in fast mode, which costs more. "
                                    "They are priced at standard rates here, so the total is low.")
    if (usage.get("cli_stats_cache") or {}).get("includes_earlier_years"):
        out["warning_earlier_years"] = ("The stats cache starts before this year, so its totals include "
                                        "earlier usage. Say so, or leave it out.")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
