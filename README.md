# ste100

A Claude Code skill that rewrites text in ASD-STE100 Simplified Technical English, the controlled language that aerospace and defence manuals are written in. Give it a long, convoluted answer, a runbook or an error message, and you get back short sentences with one meaning each.

STE was made for readers who break on ordinary technical English: people reading in a second language, people working under pressure, and machines that translate or parse text. They all trip on a word with two meanings. STE takes the choice away. Plenty of people have built STE-style rewriters. This one pairs the writing rules with a small checker script, because models are poor judges of their own sentence length and a script counts words exactly.

## Install

Clone it into your Claude Code skills folder:

```
git clone https://github.com/ClariSortAi/ste100 ~/.claude/skills/ste100
```

Or download the ZIP and copy the folder to `~/.claude/skills/ste100`. Then restart Claude Code.

Requirements: Claude Code, and Python 3 for the checker (standard library only). It works on Windows, macOS and Linux.

## Usage

Run `/ste100` with the text, or ask in plain words: "rewrite this in simplified technical english", "make this readable for our overseas team", "rewrite this for translation". It also picks up requests for maintenance steps, safety warnings, work instructions and tool descriptions.

It picks a mode by what a misreading would cost:

- Strict, for procedures, safety text, error messages, tool descriptions and anything a technician or an agent carries out. Every rule applies, with a 20-word sentence limit.
- STE-flavored, for READMEs, reports and explanations. The structure rules apply in full and the vocabulary rules loosely, with a 25-word limit.

You get the rewritten text with no preamble. Ask "what changed?" and it adds a table of rule, original and rewrite. If the text already complies, it says so and leaves it alone.

## The rules

- One word, one meaning. No synonyms for variety.
- Verbs, not nouns made from verbs: "examine the file", not "perform an examination of the file".
- Simple tenses, and the active voice in procedures.
- One instruction per sentence.
- No more than three nouns in a row.
- No semicolons and no phrasal verbs.
- The condition comes first: "If the light is red, stop the pump."
- Warnings go before the step.

`references/writing-rules.md` explains each rule group and why it exists.

## The checker

```
python scripts/ste_check.py draft.md                 # 25-word limit
python scripts/ste_check.py --mode strict draft.md   # 20-word limit
cat draft.md | python scripts/ste_check.py -
```

It counts what can be counted: sentence and paragraph length, semicolons, compound tenses, -ing verbs, passive voice, phrasal verbs and noun clusters. Each finding prints as `file:line [LABEL] message`, and the script exits non-zero when it finds anything. The skill runs it on every draft and fixes what it reports.

The noun-cluster, -ing and passive checks match word lists rather than parse grammar, so they flag some sentences that are fine. Read each hit and decide.

## What it doesn't do

- Check the approved dictionary. ASD doesn't license its list of about 900 words for redistribution, so no outside tool has it. You can request Issue 9 of the standard free at [asd-ste100.org](https://www.asd-ste100.org/).
- Bend the meaning to fit a word count. "May", "must" and "should" stay distinct, numbers and units stay exact, and a hedge that carries real uncertainty stays in.

This project is not affiliated with ASD, which owns the ASD-STE100 standard.

## License

MIT
