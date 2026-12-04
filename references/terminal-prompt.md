# Prompt to paste into Claude Code

Use this when you cannot run commands on the person's computer yourself.
Fill in the time zone, the year and the words, then replace
`<FULL CONTENTS OF scripts/collect_usage.py>` with the whole script, with
nothing left out. Send it in one code block that they can copy.

Tell them three things with it:
- It only reads files. It does not edit, create or delete anything.
- The output holds short samples of their own prompts. They should read it
  and cut anything they do not want to share before they send it.
- The output can be long. Saving it to a `.json` file and attaching the file
  works better than pasting.

````
Run the read-only command below exactly as written. Save its full output to
~/Desktop/claude-usage.json and tell me the path. Do not edit, create or
delete any other files. Do not summarize the output.

```bash
python3 - --tz <TIME ZONE> --year <YEAR> --words <word1,word2> <<'EOF' > ~/Desktop/claude-usage.json
<FULL CONTENTS OF scripts/collect_usage.py>
EOF
```
````
