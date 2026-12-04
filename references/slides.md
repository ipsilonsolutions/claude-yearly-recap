# Slides, privacy and voice

## The slides

Add these after the chat-history slides and before the closing personality
and summary card. Drop any slide the data cannot support. With the
`my-year-wrapped` skill, the slide types below are the ones its
`content.json` already supports. Without it, build plain story slides on
one HTML page.

| # | Type | What goes on it | Comes from |
|---|---|---|---|
| 1 | `terminal` | "Plot twist: you lived in the terminal." The first prompt of the year as a terminal line, with date, time and folder. Grid: sessions, prompts. | `claude_code.first_prompt`, `.sessions`, `.prompts` |
| 2 | `stats` | The busiest folder or project, shell commands run, the biggest day, prompts after 11pm. One line comparing the top tool in chat with the top word in the terminal: they often differ. | `.projects`, `.top_days`, `.after_23_before_6`, `.word_counts` |
| 3 | `termquotes` | Title from a count, for example "N pleases. M thank-yous." Up to 4 short prompts that show how they work. The latest finish in the body. | `.please`, `.thanks`, `.short_prompts`, `.samples`, `.latest_finish` |
| 4 | `stats` | Cowork, if they used it: agent prompts, sessions, first and last date. Leave it out if the numbers are small. | `desktop_agent` |
| 5 | `stats` | The cost slide (below). | `api_cost.py` output |

Add one row to the summary card: `["At API prices", "~$X (est.)"]`, with
their own number. The card has room for about 10 rows. Drop a row rather
than shrink the text.

### The cost slide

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
