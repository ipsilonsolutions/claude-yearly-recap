# Slides, privacy and voice

## The screens

The page is `assets/wrapped-template.html`. It reads one JSON object:
`{"brand": "Claude Wrapped 2026", "slides": [ ... ]}`. Each slide picks a
`type`. Colors rotate on their own; set `"palette": 0` to `7` to choose
one. Set `"duration"` in milliseconds to change how long a screen stays
up before it moves on (default 7000). `**bold**` works in `body`.
Any value such as `"$26,000"`, `"8.4B"` or `"95%"` counts up from zero.

| Type | Fields |
|---|---|
| `intro` | `kicker`, `title`, `body` |
| `terminal` | `kicker`, `title`, `lines: [{"meta"}, {"prompt"}]`, `grid` |
| `stats` | `kicker`, `title`, `body`, `grid: [[label, value]]` (2 or 4 cells), `note` |
| `toplist` | `kicker`, `title`, `items: [{"name", "value"}]` (up to 5, ranked) |
| `bars` | `kicker`, `title`, `body`, `bars: [{"label", "value", "display"?}]` (longest bar is highlighted) |
| `termquotes` | `kicker`, `title`, `body`, `quotes: [string]` (up to 4) |
| `bignumber` | `kicker`, `value`, `title`, `body`, `grid`, `note` |
| `summary` | `title`, `rows: [[label, value]]` (up to 10), `footer` |

Make these screens, in this order, and drop any the data cannot support.
Chat-history screens from `my-year-wrapped`, if any, go between 1 and 2.

| # | Type | What goes on it | Comes from |
|---|---|---|---|
| 1 | `intro` | "Your YEAR with Claude." One line that sets the tone. | |
| 2 | `terminal` | "Plot twist: you lived in the terminal." The first prompt of the year as a terminal line, with date, time and folder in `meta`. Grid: sessions, prompts. | `claude_code.first_prompt`, `.sessions`, `.prompts` |
| 3 | `toplist` | The busiest folders or projects, ranked, with prompt counts. | `.projects` |
| 4 | `bars` | When they work: prompts by hour or by month, 4 to 7 bars. Title names the peak. | `.by_hour`, `.by_month` |
| 5 | `stats` | Shell commands run, the biggest day, prompts after 11pm, and one line comparing the top tool in chat with the top word in the terminal. | `.top_days`, `.after_23_before_6`, `.word_counts` |
| 6 | `termquotes` | Title from a count, for example "N pleases. M thank-yous." Up to 4 short prompts that show how they work. The latest finish in the body. | `.please`, `.thanks`, `.short_prompts`, `.samples`, `.latest_finish` |
| 7 | `stats` | Cowork, if they used it: agent prompts, sessions, first and last date. Leave it out if the numbers are small. | `desktop_agent` |
| 8 | `bignumber` | The cost screen (below). | `api_cost.py` output |
| 9 | `summary` | The closing card. Add the row `["At API prices", "~$X (est.)"]`. Drop a row rather than shrink the text. | all of the above |

### The cost screen

- **Value:** the rounded midpoint, for example `"$12,000"`. It counts up.
- **Title:** "About $X at API prices." Round the midpoint: "$12,000", not "$11,857".
- **Body (one sentence):** the range, and why it is a floor. For example:
  "Somewhere between $Lk and $Hk. **And it's a floor:** your September
  terminal logs are gone."
- **Grid (4 cells):** total tokens ("8.4B"), cache-read share ("95%"), the most
  expensive model ("$5k+ on one model alone"), and one human number, such
  as the longest session in days or the cost per prompt.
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
