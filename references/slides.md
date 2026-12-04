# Slides, privacy and voice

## The screens

The page is `assets/wrapped-template.html`. Fill in its `WRAPPED` object:

```json
{"page_title": "Sam × Claude: 2026 Usage Wrapped", "header": "Sam × Claude",
 "seconds_per_slide": 8, "slides": [ ... ]}
```

Each slide has a `type` and a `theme`. `body` is a list of paragraphs.
`**bold**` and `\n` work in every string. Numbers such as `"5,268"`,
`"$24,000"`, `"24.0B"` or `"95.5%"` in `number` and grid `big` fields
count up from zero.

| Type | Fields |
|---|---|
| `title` | `kicker`, `title`, `body`, `note` |
| `bignum` | `kicker`, `number`, `title`, `chart: [[label, value]]` (column chart, peak highlighted), `body`, `grid`, `note` |
| `stats` | `kicker`, `number` (optional), `title`, `body`, `grid: [{"big", "label"}]` (2 or 4 cells), `note` |
| `terminal` | `kicker`, `title`, `lines: [{"text"}, {"prompt": true, "text"}]` (a prompt with no text shows a cursor), `body`, `grid` |
| `termquotes` | `kicker`, `title`, `quotes: [{"text", "caption"}]` (up to 4), `body` |
| `quotes` | `kicker`, `title`, `quotes: [{"text", "caption"}]`, `body` |
| `quote` | `kicker`, `title`, `quote`, `caption`, `big: false` for a smaller quote, `body` |
| `spotlight` | `kicker`, `name`, `sub`, `body` (one big centered name) |
| `ranked` | `kicker`, `title`, `items: [{"title", "sub"}]` (up to 5), `note` |
| `timeline` | `kicker`, `title`, `items: [{"time", "text"}]` |
| `eras` | `kicker`, `title`, `eras: [{"when", "name", "desc"}]` |
| `strike` | `kicker`, `title`, `body`, `struck: [string]`, `winner` |
| `chips` | `kicker`, `title`, `chips: [string]`, `body` |
| `persona` | `kicker`, `name`, `body`, `traits: [string]` |
| `card` | `kicker`, `title`, `rows: [[label, value]]` (up to 10), `outro`, `footnote` (the closing card, with a replay button) |

Themes: dark `sunset`, `forest`, `violet`, `hot`, `black`, `navy`,
`night`, `charcoal`, `orange`, `dusk`, `prism`, `terminal`, `terminal2`,
`ink`; light `sun`, `mint`, `cream`, `sky`, `blush`, `termlight`. Do not
put two screens with the same theme next to each other. Use `terminal`
and `termlight` for Claude Code screens, `prism` for the personality and
`ink` for the closing card.

Make these screens, in this order, and drop any the data cannot support.
Chat-history screens from `my-year-wrapped`, if any, go after 2.

| # | Type | What goes on it | Comes from |
|---|---|---|---|
| 1 | `title` | "NAME, your usage is wrapped." The date range and one line on what is inside. | `claude_code.first_prompt`, `.last_prompt` |
| 2 | `bignum` | Total prompts, with a month-by-month chart. The note names the peak month and the quietest one. | `.prompts`, `.by_month`, `desktop_agent.prompts_by_month` |
| 3 | `terminal` | "Plot twist: you lived in the terminal." The first prompt of the year, with date, time and folder. Grid: sessions, prompts. | `claude_code.first_prompt`, `.sessions`, `.prompts` |
| 4 | `spotlight` | The busiest project, with its prompt count and share. | `.projects` |
| 5 | `ranked` | The tools and names they typed most. | `.word_counts` |
| 6 | `stats` | Night shift: share of prompts after 18:00, latest finish, busiest weekday, biggest day. | `.after_18_before_6`, `.after_23_before_6`, `.latest_finish`, `.by_weekday`, `.top_days` |
| 7 | `termquotes` | "N pleases.\nM thank-yous." Up to 4 short prompts that show how they work. | `.please`, `.thanks`, `.short_prompts`, `.samples` |
| 8 | `stats` | The longest session, if the stats cache has one. | `cli_stats_cache.longest_session` |
| 9 | `stats` | Cowork, if they used it: agent prompts, sessions, first date, peak month. | `desktop_agent` |
| 10 | `stats` | The cost screen (below). | `api_cost.py` output |
| 11 | `ranked` | Where the money would go: the top 5 models by cost, with tokens. | `api_cost.py` `by_model` |
| 12 | `persona` | A personality name with 3 or 4 traits, each backed by a number above. | all of the above |
| 13 | `card` | The closing card. Include `["At API prices", "~$X (est.)"]`. Drop a row rather than shrink the text. The footnote says what the data does not cover. | all of the above |

### The cost screen

- **Theme:** `hot`. **Kicker:** "The bill you did not get".
- **Title:** "About $X at API prices." Round the midpoint: "$12,000", not "$11,857".
- **Body (one sentence):** the range, and why it is a floor. For example:
  "Somewhere between $Lk and $Hk. **And it's a floor:** your September
  terminal logs are gone."
- **Grid (4 cells):** total tokens ("8.4B"), cache-read share ("95%"), the most
  expensive model ("$5k+ on one model alone"), and cost per prompt.
- **Note:** "Today's API list prices for each model you used. Chats in the
  app not included."
- Never call it "what you spent" or "what you owe".

## Privacy: leave these out, even when they are in the data

- Credentials, keys, tokens, account IDs, login steps, vault names.
- Other people's names in prompts, unless they are a public figure or the
  person asks for them. Use a role instead: "a teammate", "a client".
- Customer and employee personal data: addresses, phone numbers, emails,
  employee IDs.
- HR matters: hiring, firing, offboarding, contracts, pay.
- Health, money troubles and anything else the person would wince to see
  on a screen at work.
- Exact file paths that reveal a client or a private project. Shorten
  `~/Dev/acme-billing` to "a billing repo" when in doubt.

The collector already drops prompts that look like they hold secrets and
masks emails and phone numbers. It cannot catch everything. Read each quote
yourself before it goes on a slide.

## Voice

- Like a friend who has the receipts. Specific, warm, honest, never mean.
  Tease habits, not people.
- Short sentences. A slide is read in a few seconds. Titles up to about 8
  words, body up to about 45.
- Keep the person's own swearing when you quote them. Do not add your own.
- Follow the person's style preferences on the page too. If they banned em
  dashes, the page has none.
- If Claude made a real mistake in the data (a wrong number, a bad
  estimate), it can go on a slide. Owning it makes the rest believable.
