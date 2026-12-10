---
name: ste100
description: >-
  Rewrite or author text in ASD-STE100 Simplified Technical English — the
  controlled-language standard (Issue 9, 53 rules) used for aerospace and
  defence documentation. Use this skill whenever the user says "STE",
  "STE100", "ASD-STE100", "Simplified Technical English", "simplified
  english", "controlled language", or invokes /ste100. Also use it — even
  when the standard is never named — whenever the user asks for text that
  must survive non-native readers, translation, or machine parsing: "write
  this so anyone can follow it", "make this readable for our overseas
  team", "plain technical english", "unambiguous instructions", "rewrite
  this for translation", "simplify this manual/SOP/runbook/error
  message/tool description", or asks for maintenance steps, safety
  warnings, work instructions, or agent-facing tool text. Prefer this skill
  over generic "simplify" or "plain language" rewriting when the text is
  technical or procedural, because STE has hard mechanical limits (20/25
  word sentences, no semicolons, no compound tenses, no phrasal verbs,
  3-noun maximum) that generic simplification does not enforce.
---

# ASD-STE100 Simplified Technical English

STE is a controlled language. It exists because three kinds of reader
break on ordinary technical English: people reading a second language,
people working under pressure, and machines that translate or parse.
They all fail the same way — they hit a word with two meanings and pick
the wrong one. STE removes the choice rather than clarifying it.

That framing matters for how you apply this skill. You are not making
text "simpler" or "friendlier". You are removing ambiguity, and those
are different goals that sometimes pull apart. A stiffer sentence with
one reading beats a graceful sentence with two.

## Pick a mode first

**Strict** — procedures, work instructions, safety text, error messages,
tool descriptions, API docs, anything an agent or a technician executes.
Apply every rule. Sentence limit 20 words.

**STE-flavored** — READMEs, explanatory prose, reports, handoff notes.
Apply the structural rules fully. Treat the vocabulary rules as
direction rather than law, so the text stays readable. Sentence limit
25 words.

Choose based on the cost of a misreading. If a wrong reading breaks a
machine, injures somebody, or corrupts data, go strict. Say which mode
you chose only if the user asks or the choice is genuinely arguable.

## The rules

Full detail is in `references/writing-rules.md`. Read it when you need
the reasoning behind a rule or the section-by-section breakdown. The
working subset:

- **One word, one meaning, one part of speech.** Never rotate synonyms
  for variety. Repetition is correct here.
- **Verbs, not nominalizations.** "Examine the file", not "perform an
  examination of the file".
- **Simple tenses only.** Infinitive, imperative, simple past, present,
  future. No present perfect ("has completed"), no past perfect.
- **No -ing as a verb.** "The system records", not "the system is
  recording". The -ing form is fine as a noun (`bearing`, `coating`).
- **Active voice** in procedures. Passive only in descriptive text, and
  only when the actor genuinely does not matter.
- **One instruction per sentence.** 20 words strict, 25 descriptive.
- **Maximum three nouns in a row.** Break longer piles with a
  preposition.
- **No semicolons.** Write two sentences.
- **No phrasal verbs.** "Start the pump", not "fire up the pump".
- **Condition before instruction.** "If the light is red, stop the
  pump."
- **Six sentences per paragraph, one topic.** Use vertical lists freely
  — the standard wants them.
- **Warnings before the step**, never inside or after it.

## Check the work mechanically

Most of these rules are countable, so count them instead of eyeballing:

```bash
python scripts/ste_check.py draft.md                 # 25-word limit
python scripts/ste_check.py --mode strict draft.md   # 20-word limit
cat draft.md | python scripts/ste_check.py -
```

It reports `file:line [LABEL] message -> offending span` and exits
non-zero when it finds anything.

Run it on your draft before returning it. Then fix what it finds and run
it again. This is the part that makes the skill reliable rather than
aspirational — the model's judgment about its own sentence length is
poor, and a word count is not.

**Treat findings as questions, not verdicts.** `CLUSTER`, `ING` and
`VOICE` use word lists rather than a grammar parser, so they produce
false positives on ordinary sentences. When a flagged sentence is
genuinely correct, leave it and move on. Do not contort good text to
score zero. If the same false positive keeps appearing, add the word to
`FUNCTION_WORDS` in the script.

The checker cannot verify vocabulary. ASD does not license the ~900-word
approved dictionary for redistribution, so no external tool has it. Get
Issue 9 free from asd-ste100.org if you need real dictionary compliance.
Without it, apply the principle: the plainest common word, used the same
way every time.

## Output

Return the rewritten text alone. No preamble, no summary of what you
changed, no apology for the register. The user asked for STE, so give
them STE and let it speak.

Two exceptions:

- If the user asks what changed, add a short table: rule, original,
  rewrite.
- If you deliberately broke a rule to protect meaning, say so in one
  line. This happens with domain terms that have no plain equivalent,
  and with proper names.

If the text already complies, say so and change nothing. Rewriting
compliant text to look busy is worse than leaving it.

## What not to flatten

STE constrains form, not truth. Keep these intact even when a rule
pushes against them:

- **Modality.** "May", "must" and "should" mean different things. Never
  collapse them into one.
- **Precision.** Do not round numbers, drop units, or generalize a
  specific part name to hit a word count.
- **Hedges that carry real uncertainty.** "The cause is probably X" is
  honest. "The cause is X" is a different and possibly false claim.
- **Domain terms with no plain synonym.** Define once, then reuse.

When a rule and the meaning conflict, the meaning wins. Note the
exception and move on.
