#!/usr/bin/env python3
"""Read-only summary of one year of Claude Code and Claude Desktop (Cowork) usage.

Runs on the person's own computer. It only reads files and prints JSON.
It never writes, deletes or sends anything. Standard library only.

Usage:
  python3 collect_usage.py --tz Europe/Berlin [--year 2026] [--samples 30]
      [--claude-dir ~/.claude] [--desktop-dir PATH] [--words asana,jira]

Sources it looks for:
  1. Claude Code prompt history:   ~/.claude/history.jsonl
  2. Claude Code transcripts:      ~/.claude/projects/**/*.jsonl
     (Claude Code removes old transcripts, by default after about 30 days)
  3. Claude Code stats cache:      any ~/.claude/*.json that holds "modelUsage"
     (the CLI's own running totals; it survives transcript cleanup)
  4. Claude Desktop agent mode:    macOS  ~/Library/Application Support/Claude/local-agent-mode-sessions
                                   Windows %APPDATA%/Claude/local-agent-mode-sessions
                                   Linux  ~/.config/Claude/local-agent-mode-sessions
Missing sources are skipped and reported.

Privacy: prompts that look like they hold secrets are dropped from the samples,
emails and phone numbers are masked, and the home folder is shown as ~. Read the samples before
you quote any of them.
"""
import argparse, collections, datetime, glob, json, os, re, sys
from zoneinfo import ZoneInfo

SECRET = re.compile(r"(sk-[A-Za-z0-9]|pk_[A-Za-z0-9]|ghp_|github_pat_|xox[bpa]-|AKIA[0-9A-Z]{12}|"
                    r"password|passwd|api[ _-]?key|secret|token\s*[:=]|bearer\s|BEGIN [A-Z ]*PRIVATE KEY)", re.I)
LONG_RANDOM = re.compile(r"(?=\S*\d)(?=\S*[A-Za-z])[A-Za-z0-9_\-/+=]{24,}")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+?\d[\d \-()]{8,}\d")
NOISE = ("<", "Caveat:", "[Request interrupted")
HOME = os.path.expanduser("~")


def safe_sample(text):
    """Return a quotable version of a prompt, or None if it may hold a secret."""
    if SECRET.search(text) or LONG_RANDOM.search(text):
        return None
    text = EMAIL.sub("[email]", text)
    text = PHONE.sub("[phone]", text)
    return text.replace(HOME, "~")


def parse_ts(value, tz):
    if isinstance(value, (int, float)):
        return datetime.datetime.fromtimestamp(value / 1000, tz)
    return datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(tz)


def read_jsonl(path):
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue
    except OSError:
        return


def prompt_text(rec):
    """The text a person typed, or None for tool results, meta lines and subagent turns."""
    if rec.get("type") != "user" or rec.get("isMeta") or rec.get("isSidechain"):
        return None
    content = (rec.get("message") or {}).get("content")
    if isinstance(content, list):
        if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in content):
            return None
        content = "\n".join(x.get("text", "") for x in content if isinstance(x, dict) and x.get("type") == "text")
    if not isinstance(content, str) or not content.strip() or content.lstrip().startswith(NOISE):
        return None
    return content.strip()


class TokenTally:
    """Token counts per model and per month, with each reply counted once."""

    FIELDS = ("input", "output", "cache_read", "cache_write", "cache_write_5m", "cache_write_1h", "replies")

    def __init__(self):
        self.seen = set()
        self.duplicates = 0
        self.by_model = collections.defaultdict(collections.Counter)
        self.by_month = collections.defaultdict(collections.Counter)
        self.speed = collections.Counter()

    def add(self, rec, tz, year, skip_until=None):
        if rec.get("type") != "assistant" or not rec.get("timestamp"):
            return
        msg = rec.get("message") or {}
        usage = msg.get("usage") or {}
        if not usage:
            return
        key = (msg.get("id"), rec.get("requestId"))
        if key[0]:
            if key in self.seen:          # streamed replies are logged once per content block
                self.duplicates += 1
                return
            self.seen.add(key)
        when = parse_ts(rec["timestamp"], tz)
        if when.year != year:
            return
        if skip_until and when.date() <= skip_until:
            return
        cc = usage.get("cache_creation") or {}
        row = {
            "input": usage.get("input_tokens") or 0,
            "output": usage.get("output_tokens") or 0,
            "cache_read": usage.get("cache_read_input_tokens") or 0,
            "cache_write": usage.get("cache_creation_input_tokens") or 0,
            "cache_write_5m": cc.get("ephemeral_5m_input_tokens") or 0,
            "cache_write_1h": cc.get("ephemeral_1h_input_tokens") or 0,
            "replies": 1,
        }
        self.by_model[msg.get("model", "unknown")].update(row)
        self.by_month[when.strftime("%Y-%m")].update(row)
        self.speed[str(usage.get("speed") or "standard")] += 1

    def result(self):
        return {
            "duplicate_lines_skipped": self.duplicates,
            "by_model": {m: dict(c) for m, c in sorted(self.by_model.items())},
            "by_month": {m: dict(c) for m, c in sorted(self.by_month.items())},
            "speed": dict(self.speed),
        }


def find_stats_cache(claude_dir):
    """The CLI's own running totals. Looks for a top-level JSON file that holds modelUsage."""
    for path in sorted(glob.glob(os.path.join(claude_dir, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(data, dict) and isinstance(data.get("modelUsage"), dict):
            return path, data
    return None, None


def desktop_dir_default():
    candidates = [
        os.path.join(HOME, "Library", "Application Support", "Claude", "local-agent-mode-sessions"),
        os.path.join(os.environ.get("APPDATA", ""), "Claude", "local-agent-mode-sessions"),
        os.path.join(HOME, ".config", "Claude", "local-agent-mode-sessions"),
    ]
    return next((c for c in candidates if c and os.path.isdir(c)), candidates[0])


def activity(prompts, sessions, samples_wanted, words):
    C = collections.Counter
    low = [p[1].lower() for p in prompts]
    late = [p for p in prompts if p[0].hour >= 23 or p[0].hour < 6]
    # 23:xx comes before 00:xx-05:xx, so shift the small hours past midnight.
    latest = max(late, key=lambda p: (p[0].hour + (24 if p[0].hour < 12 else 0)) * 60 + p[0].minute) if late else None
    short, samples = [], []
    for when, text, _, _ in prompts:
        s = safe_sample(text.replace("\n", " "))
        if not s or s.startswith("[Pasted text"):
            continue
        if len(s) <= 40:
            short.append({"date": when.strftime("%Y-%m-%d"), "text": s})
        elif len(s) <= 200:
            samples.append({"date": when.strftime("%Y-%m-%d %H:%M"), "text": s})
    first = prompts[0]
    return {
        "prompts": len(prompts),
        "sessions": len(sessions),
        "first_prompt": {"date": first[0].strftime("%Y-%m-%d %H:%M"), "project": first[2],
                         "text": (safe_sample(first[1]) or "(hidden: looked like it held a secret)")[:200]},
        "last_prompt": prompts[-1][0].strftime("%Y-%m-%d %H:%M"),
        "by_month": dict(sorted(C(p[0].strftime("%Y-%m") for p in prompts).items())),
        "top_days": C(p[0].strftime("%Y-%m-%d") for p in prompts).most_common(5),
        "by_weekday": C(p[0].strftime("%a") for p in prompts).most_common(),
        "by_hour": dict(sorted(C(p[0].hour for p in prompts).items())),
        "after_23_before_6": len(late),
        "after_18_before_6": sum(1 for p in prompts if p[0].hour >= 18 or p[0].hour < 6),
        "latest_finish": {"when": latest[0].strftime("%Y-%m-%d %H:%M"),
                          "text": (safe_sample(latest[1]) or "(hidden)")[:80]} if latest else None,
        "projects": C(p[2] for p in prompts).most_common(8),
        "please": sum(bool(re.search(r"\bpls\b|\bplease\b", x)) for x in low),
        "thanks": sum(bool(re.search(r"\bthank|\bthx\b|\bty\b", x)) for x in low),
        "swears": sum(bool(re.search(r"fuck|shit|wtf|damn", x)) for x in low),
        "word_counts": {w: sum(x.count(w) for x in low) for w in words},
        "short_prompts": short[:40],
        "samples": samples[-samples_wanted:] if samples_wanted else [],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tz", default="UTC", help="IANA time zone, e.g. Europe/Berlin")
    ap.add_argument("--year", type=int, default=datetime.date.today().year)
    ap.add_argument("--claude-dir", default="~/.claude")
    ap.add_argument("--desktop-dir", default=None)
    ap.add_argument("--samples", type=int, default=30, help="prompt samples to include (0 for none)")
    ap.add_argument("--words", default="", help="comma-separated words to count in prompts")
    a = ap.parse_args()
    tz = ZoneInfo(a.tz)
    claude_dir = os.path.expanduser(a.claude_dir)
    desktop_dir = os.path.expanduser(a.desktop_dir) if a.desktop_dir else desktop_dir_default()
    words = [w.strip().lower() for w in a.words.split(",") if w.strip()]
    out = {"note": "Read-only summary. Covers only what is still on this computer.",
           "year": a.year, "time_zone": a.tz, "sources_found": {}}

    # 3. Stats cache first: transcript tokens inside its window would be counted twice.
    cache_path, cache = find_stats_cache(claude_dir)
    cache_until = None
    if cache:
        last = cache.get("lastComputedDate")
        try:
            cache_until = datetime.date.fromisoformat(str(last)[:10]) if last else None
        except ValueError:
            cache_until = None
        first = str(cache.get("firstSessionDate") or "")[:10]
        longest = cache.get("longestSession") or {}
        out["cli_stats_cache"] = {
            "file": cache_path.replace(HOME, "~"),
            "first_session": first or None,
            "last_computed": str(last) if last else None,
            "includes_earlier_years": bool(first) and first < f"{a.year}-01-01",
            "total_sessions": cache.get("totalSessions"),
            "total_messages": cache.get("totalMessages"),
            "longest_session": {
                "messages": longest.get("messageCount"),
                "days": round((longest.get("duration") or 0) / 86_400_000, 1),
                "started": longest.get("timestamp"),
            } if longest else None,
            "model_usage": {
                m: {"input": u.get("inputTokens") or 0, "output": u.get("outputTokens") or 0,
                    "cache_read": u.get("cacheReadInputTokens") or 0,
                    "cache_write": u.get("cacheCreationInputTokens") or 0}
                for m, u in cache["modelUsage"].items() if isinstance(u, dict)
            },
        }
    out["sources_found"]["cli_stats_cache"] = bool(cache)

    # 1 + 2. Claude Code prompts and tokens.
    prompts, sessions = [], set()
    cli_tokens = TokenTally()
    transcripts = glob.glob(os.path.join(claude_dir, "projects", "**", "*.jsonl"), recursive=True)
    for path in transcripts:
        sid = os.path.basename(path)[:-6]
        for rec in read_jsonl(path):
            text = prompt_text(rec)
            if text and rec.get("timestamp"):
                prompts.append((parse_ts(rec["timestamp"], tz), text, (rec.get("cwd") or "?").replace(HOME, "~"), sid))
                sessions.add(sid)
            cli_tokens.add(rec, tz, a.year, skip_until=cache_until)
    history = os.path.join(claude_dir, "history.jsonl")
    if os.path.exists(history):
        seen = {p[1][:60] for p in prompts}
        for rec in read_jsonl(history):
            text = (rec.get("display") or "").strip()
            if text and not text.startswith(NOISE) and text[:60] not in seen and rec.get("timestamp"):
                prompts.append((parse_ts(rec["timestamp"], tz), text, (rec.get("project") or "?").replace(HOME, "~"),
                                rec.get("sessionId") or ""))
                sessions.add(rec.get("sessionId"))
    prompts = sorted(p for p in prompts if p[0].year == a.year)
    sessions = {p[3] for p in prompts if p[3]}
    out["sources_found"]["cli_history"] = os.path.exists(history)
    out["sources_found"]["cli_transcript_files"] = len(transcripts)
    out["claude_code"] = activity(prompts, sessions, a.samples, words) if prompts else None
    out["claude_code_tokens"] = cli_tokens.result()
    if cache_until:
        out["claude_code_tokens"]["note"] = (f"Transcript replies up to {cache_until} are left out here because the "
                                             "stats cache already counts them.")
    out["subagent_files"] = len([p for p in transcripts if "subagent" in p])

    # 4. Claude Desktop agent mode (Cowork).
    # os.walk, not glob: the transcripts sit under a hidden .claude/projects folder, which glob("**") skips.
    # audit*.jsonl repeats a subset of the same replies, so read it only when no transcripts exist.
    desk_all = [os.path.join(r, f) for r, _, fs in os.walk(desktop_dir) for f in fs if f.endswith(".jsonl")]
    desk_files = [p for p in desk_all if not os.path.basename(p).startswith("audit")] or desk_all
    out["sources_found"]["desktop_agent_files"] = len(desk_files)
    if desk_files:
        d_prompts, d_sessions, d_tokens, d_seen = [], set(), TokenTally(), set()
        for path in desk_files:
            for rec in read_jsonl(path):
                text = prompt_text(rec)
                if text and rec.get("timestamp") and rec.get("uuid") not in d_seen:
                    if rec.get("uuid"):
                        d_seen.add(rec["uuid"])
                    when = parse_ts(rec["timestamp"], tz)
                    if when.year == a.year:
                        d_prompts.append(when)
                        d_sessions.add(rec.get("sessionId") or path)
                d_tokens.add(rec, tz, a.year)
        d_prompts.sort()
        out["desktop_agent"] = {
            "prompts": len(d_prompts), "sessions": len(d_sessions),
            "first_prompt": d_prompts[0].strftime("%Y-%m-%d %H:%M") if d_prompts else None,
            "last_prompt": d_prompts[-1].strftime("%Y-%m-%d %H:%M") if d_prompts else None,
            "prompts_by_month": dict(sorted(collections.Counter(p.strftime("%Y-%m") for p in d_prompts).items())),
            "subagent_files": len([p for p in desk_files if "subagent" in p]),
            "tokens": d_tokens.result(),
        }

    if not prompts and not desk_files and not cache:
        sys.exit("No Claude Code or Claude Desktop history found. Check --claude-dir and --desktop-dir.")
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
