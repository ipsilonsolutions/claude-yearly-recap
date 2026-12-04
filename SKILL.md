---
name: usage-wrapped
description: Add Claude Code and Cowork stats, plus an estimate of what the year would cost at API prices, to a Claude Wrapped or year in review. Use when someone asks for their Claude Code stats, how much their Claude usage would cost at API prices, or a Wrapped that covers the terminal and agent sessions.
---

# Usage Wrapped

This skill reads the Claude Code and Claude Desktop (Cowork) history on the
person's computer and turns it into slides for a Wrapped-style year in
review: terminal habits, Cowork agent sessions, and what all of it would have
cost at API list prices.

The page is a Wrapped-style story: full-screen screens that move from
left to right, with progress bars along the top, a pause button, bold
gradient themes, big type, column charts and numbers that count up. Build it from
`assets/wrapped-template.html` and do not restyle it. If a
`my-year-wrapped` skill is available, use it for the chat-history
findings and add them as extra screens in the same template.

Every number on the page must come from the scripts' output. Every quote
must be the person's own words. A made-up number is worse than no slide.

## 1. Start

Say in one line what you are about to do. Defaults:
- **Year:** the current year.
- **Time zone:** the one in the conversation's context. Ask only if you have none.
  It matters: people who work across time zones look like night owls.
- Tell the person that the scripts only read files and change nothing.

## 2. Collect the data from their computer

`scripts/collect_usage.py` is read-only and uses the Python standard library
only. It reads four sources and skips the ones it cannot find:

| Source | Path | Survives cleanup? |
|---|---|---|
| Claude Code prompt history | `~/.claude/history.jsonl` | Yes, prompts only |
| Claude Code transcripts | `~/.claude/projects/**/*.jsonl` | No, removed after about 30 days by default |
| Claude Code stats cache | any `~/.claude/*.json` with `modelUsage` | Yes, running token totals |
| Claude Desktop agent mode (Cowork) | `~/Library/Application Support/Claude/local-agent-mode-sessions` on macOS | Yes |

Pick the first route that works:

- **You have a shell on their computer.** Pipe the script in, so that no file
  is written there:
  `python3 - --tz <TZ> --year <YEAR> --words <their tools> <<'EOF'` then the
  full contents of `scripts/collect_usage.py`, then `EOF`.
- **No shell, but they use Claude Code.** Give them a prompt to paste into
  Claude Code, built from `references/terminal-prompt.md`. Put the full
  script inside it. Ask them to save the output as a `.json` file and attach
  it, because it is often too long to paste.
- **Neither.** Ask them to attach `~/.claude/history.jsonl`, and run the
  script on it with `--claude-dir` set to the folder that holds it. On a
  Mac, Cmd+Shift+. in Finder shows hidden folders.

For `--words`, pass the tools and project names you saw in their history,
such as `asana,jira,railway`.

If the person does not use Claude Code or Cowork, skip this skill and say
nothing about it.

## 3. Estimate the API cost

```bash
python3 scripts/api_cost.py usage.json
```

- Open `references/pricing.json` first. If `as_of` is more than a month
  old, or the output lists `unpriced_models`, fetch the pricing page in its
  `source` field and update the file before you continue.
- The result is a range. Many logs do not say whether a cache write lasted
  5 minutes or 1 hour, and 1-hour writes cost more. Give the range, then
  the midpoint as the headline ("about $X").
- Call it what it is: **what this usage would cost at API list prices**.
  It is not what the person paid. A subscription is priced differently.
- The number is a floor. Say why: transcripts that were already removed,
  and chats in the Claude apps, which have no token data.

## 4. Build the page

1. Follow `references/slides.md`: which screens to make, the fields each
   screen type takes, what goes on the cost screen, the privacy rules and
   the voice.
2. Copy `assets/wrapped-template.html`. Replace only the `WRAPPED`
   object near the bottom. Leave the CSS and the rest of the JavaScript
   alone.
3. The object must stay valid JSON, and no string may contain `</script`.
   Every string is escaped; `**bold**` and `\n` line breaks are the only
   markup.

## 5. Check and deliver

Before you send anything:
- Check every number on the page against `usage.json` or the
  `api_cost.py` output.
- Check every quote against the `samples` or `short_prompts` in `usage.json`.
- Read every quote again for names, credentials, customer data and anything
  the person would not want on a screen at work.
- Open the page at phone size (about 390 by 844) and step through every
  screen with the arrow keys. If a screen runs off the bottom, shorten its
  text. Do not make it smaller.

Send the page, then reply with 4 to 6 highlights and one line on what the
data did not cover.

## Pitfalls we hit, so you do not have to

- **Count each reply once.** Claude Code logs a streamed reply once per
  content block, and every line repeats the same `usage`. Without
  de-duplication by message id, token counts come out several times too
  high. The collector does this for you.
- **Do not scale one month up to a year.** Transcripts on disk often cover
  only the last few weeks. One test run scaled a single month to the year
  and came out about 15 times too low. The stats cache and the Cowork
  sessions held most of the year.
- **Do not count the same tokens twice.** The stats cache already counts
  transcript replies up to its `lastComputedDate`. The collector leaves
  those replies out of the transcript totals.
- **Cache reads are most of the tokens, not most of the money.** In one
  real run they were about 95% of all tokens. Cache writes and output often
  cost more.
- **Prompt counts and token counts cover different periods.** Prompt history
  reaches back further than the transcripts. Say which period each number
  covers.
- **The stats cache can include earlier years.** If `includes_earlier_years`
  is true, say so on the slide or leave that source out.
- **Cowork transcripts live in hidden folders.** They sit under a
  `.claude/projects` folder inside each session, and Python's
  `glob("**")` skips hidden folders. A glob finds only the `audit.jsonl`
  files, which repeat part of the same replies. The collector walks the
  folders with `os.walk` and reads `audit.jsonl` only when nothing else
  is there.
