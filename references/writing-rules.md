# ASD-STE100: the writing rules

ASD-STE100 is a controlled language for technical documents. People also
call it Simplified Technical English, or STE. ASD owns the standard. The
letters ASD mean the Aerospace, Security and Defence Industries
Association of Europe.

The aerospace industry started this work in the late 1970s. The first
release came in 1986, as the AECMA Simplified English Guide. STE became
an international standard in 2025.

The current edition is Issue 9, from January 2025. Issue 9 contains 53
writing rules and about 900 approved words.

## What this document is, and is not

This document explains the rule categories. It does not do these things:

- It does not repeat the text of the standard.
- It does not contain the approved word list. ASD does not license that
  list for use in other documents.
- It does not use the official rule numbers. The labels in this document
  belong to this skill only.

The official copy is free. Request Issue 9 at asd-ste100.org. Read this
document for direction. Read Issue 9 for authority.

This document obeys its own rules. To prove that, run the checker on it:

```
python scripts/ste_check.py references/writing-rules.md
```

## Why STE exists

Three groups read technical English:

- People who read English as a second language.
- People who work under time pressure, or in noise, or in danger.
- Machines that translate or parse the text.

All three fail in the same way. They meet a word with two meanings and
they choose the wrong one.

STE removes the choice. One word carries one meaning. One sentence
carries one instruction.

## Section 1 - Words

- Use only approved words. Use each word in its approved meaning.
- Give each word one part of speech. If `oil` is a noun, do not write
  "oil the bearing". Write "apply oil to the bearing".
- Use the shortest and most common word that is correct.
- Use the same word for the same thing every time. Do not use synonyms
  for variety. Variety is a literary value. It is not a technical value.
- Use verbs, not nouns made from verbs. Write "examine the file", not
  "perform an examination of the file".
- Define a technical term once. Then use it without change.

## Section 2 - Noun clusters

- Use a maximum of three nouns together.
- Break longer clusters with prepositions or with a relative clause.

Example of a fault: `coding agent session record`. That is four nouns.
The reader cannot tell which noun modifies which.

Example of a correction: `the record of a session with a coding agent`.

## Section 3 - Verbs

Use these forms:

- the infinitive
- the imperative
- the simple present
- the simple past
- the simple future
- the past participle, as an adjective only

Do not use these forms:

- the present perfect, such as "have received"
- the past perfect, such as "had received"
- other compound tenses
- the -ing form as a verb

The -ing form is correct as a technical noun. `Bearing` and `coating`
are nouns. `The system is recording` is a verb, so it is a fault. Write
`the system records`.

Use the active voice for all procedures. The passive voice is correct in
descriptive text, but only when the actor is unknown or has no
importance to the reader.

## Section 4 - Sentences

- Write one instruction in one sentence.
- Do not remove the subject, the verb or the article to save space. The
  reader loses the meaning, and the machine loses it too.
- Keep the parts of the sentence in a natural order.
- Put the condition first, then the instruction. Write "If the light is
  red, stop the pump". Do not write "Stop the pump if the light is red".

## Section 5 - Procedures

- The limit for a procedural sentence is 20 words.
- Start each step with a command verb.
- Give one step per number.
- Use a vertical list for a sequence of steps.
- Use a vertical list for more than three conditions.

## Section 6 - Descriptive text

- The limit for a descriptive sentence is 25 words.
- The limit for a paragraph is six sentences.
- Write one topic in one paragraph.
- Start the paragraph with the topic.

## Section 7 - Safety instructions

- Put the warning before the step, not inside it or after it.
- Start with the command or the condition.
- Say what happens if the reader ignores the warning.

## Section 8 - Punctuation

- Use standard English punctuation, but do not use the semicolon.
- Replace a semicolon with two sentences.
- Use the hyphen only in approved compound words.

## Section 9 - Writing practice

- Do not use phrasal verbs. Their meaning is not clear from their parts.
  Write "start the pump", not "fire up the pump".
- Do not use slang, idiom or jargon.
- Do not use a word that has a second meaning in ordinary speech, if the
  ordinary meaning could confuse the reader.

## The checker labels

The checker in `scripts/ste_check.py` uses these labels:

| Label | Meaning | Section |
|---|---|---|
| `LENGTH` | The sentence is too long | 5, 6 |
| `PARA` | The paragraph has more than six sentences | 6 |
| `SEMICOLON` | The text contains a semicolon | 8 |
| `TENSE` | The text contains a compound tense | 3 |
| `ING` | The text uses an -ing form as a verb | 3 |
| `VOICE` | The text is possibly in the passive voice | 3 |
| `PHRASAL` | The text contains a phrasal verb | 9 |
| `CLUSTER` | The text contains more than three nouns together | 2 |

The checker cannot test Section 1. The approved word list is not
available for use in a tool. A person must judge the words.

The labels `CLUSTER`, `ING` and `VOICE` use word lists, not grammar.
They report false results on ordinary text. Read each result and decide.

## Sources

- ASD-STE100 official site: https://www.asd-ste100.org/
- About STE: https://www.asd-ste100.org/about_STE.html
- The ASD Europe page for the standard:
  https://www.asd-europe.org/standards-specifications/simplified-technical-english/
- TechScribe summary:
  https://www.techscribe.co.uk/techw/asd-simplified-technical-english.htm
