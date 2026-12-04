# Claude Yearly Recap

`usage-wrapped` is a skill for Claude that adds your **Claude Code** and **Cowork** year to a
Wrapped-style year in review, and estimates **what all of it would have
cost at API list prices**.

Chat history only tells half the story if you live in the terminal. This
skill reads the history Claude Code and Claude Desktop keep on your own
computer and turns it into slides: your busiest folders, your night-shift
hours, how often you say please, and a token bill you never had to pay.

## What it reads

| Source | Where | Notes |
|---|---|---|
| Claude Code prompt history | `~/.claude/history.jsonl` | Reaches back the furthest |
| Claude Code transcripts | `~/.claude/projects/**/*.jsonl` | Removed after about 30 days by default |
| Claude Code stats cache | `~/.claude/*.json` with `modelUsage` | Running token totals that survive cleanup |
| Claude Desktop agent mode (Cowork) | `~/Library/Application Support/Claude/local-agent-mode-sessions` (macOS) | Also checks the Windows and Linux paths |

## Privacy

- Both scripts **only read**. They never write, delete or send anything.
- The collector uses the Python standard library only. No installs.
- Prompt samples skip anything that looks like a key, token or password,
  and mask emails, phone numbers and your home folder.
- Read the output before you share it. No filter catches everything.

## Use it as a skill

- **Claude (web or desktop):** download `usage-wrapped.skill` from the
  [latest release](https://github.com/ipsilonsolutions/claude-yearly-recap/releases/latest)
  and add it as a skill, then ask for
  "my Claude Wrapped with Claude Code and API cost".
- **Claude Code:** clone the repo into your skills folder under the skill's
  own name:

  ```bash
  git clone https://github.com/ipsilonsolutions/claude-yearly-recap.git \
    ~/.claude/skills/usage-wrapped
  ```

Claude builds one self-contained HTML page from
`assets/wrapped-template.html`: full-screen story screens that move from
left to right, with progress bars, gradient themes, column charts, a
personality screen, a closing summary card and numbers that count up. Tap
the right side or swipe to go forward, tap the left side to go back, and
use the button to pause. Arrow keys and the space bar work on a computer.
Open the template in a browser to see it with demo data.

It works well next to a chat-history Wrapped skill such as
`my-year-wrapped`, whose findings become extra screens.

## Run the scripts yourself

Both scripts need Python 3.9 or later (for `zoneinfo`).

```bash
# 1. Collect (read-only). Use your own time zone.
python3 scripts/collect_usage.py --tz Europe/Berlin --year 2026 \
  --words jira,railway > usage.json

# 2. Estimate the API cost.
python3 scripts/api_cost.py usage.json
```

`api_cost.py` prints a range per source and per model. From the test data:

```json
"total": {"low": 44.01, "high": 51.7, "midpoint": 47.85,
          "tokens": 53554696, "cache_read_share": 0.956}
```

The low end prices cache writes of unknown length as 5-minute writes, the
high end as 1-hour writes.

## Keep the prices current

Prices live in `references/pricing.json`, with the date they were checked
and the source page. Update the file when Anthropic changes its prices or
ships a new model. Claude is told to check the date and refresh the file
before it publishes a number.

## Limits

- It is an estimate of **API value**, not what you paid. Subscriptions are
  priced differently.
- Chats in the Claude apps have no token data, so they are not in the cost.
- Transcripts that Claude Code already removed are gone. The stats cache
  covers part of that gap, not all of it.
- Fast-mode replies are priced at standard rates, and the script warns you
  when it finds them.

## License

MIT. See `LICENSE`.
