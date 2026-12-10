#!/usr/bin/env python3
"""
ste_check.py - mechanical checker for ASD-STE100 Simplified Technical English.

Checks only the rules that can be verified without understanding meaning:
sentence length, banned tenses, semicolons, -ing verbs, noun clusters,
paragraph length, phrasal verbs, and passive voice.

WHAT THIS CANNOT DO
  - It does not check the ~900-word approved dictionary. ASD does not license
    the word list for redistribution, so no tool outside the standard can.
  - Noun-cluster, -ing, and passive detection use word lists, not a real
    part-of-speech tagger. Expect false positives on ordinary prose.

So treat every hit as a question, not a verdict. A writer who understands the
sentence decides. The checker only makes sure nothing goes unexamined.

Usage:
  python ste_check.py FILE [FILE...]        # descriptive limit, 25 words
  python ste_check.py --mode strict FILE    # procedural limit, 20 words
  python ste_check.py --quiet FILE          # counts only
  cat draft.md | python ste_check.py -
"""

import argparse
import re
import sys

DESCRIPTIVE_MAX_WORDS = 25   # descriptive text
PROCEDURAL_MAX_WORDS = 20    # procedures and instructions
MAX_SENTENCES_PER_PARA = 6   # descriptive paragraphs

# Phrasal verbs. Meaning is not predictable from the parts.
PHRASAL_VERBS = [
    "add up", "back up", "blow up", "break down", "bring up", "build up",
    "call off", "carry on", "carry out", "check out", "come up", "cut off",
    "dig into", "drill into", "end up", "figure out", "fill in", "find out",
    "get rid of", "give up", "go over", "go through", "hand over", "hold on",
    "keep on", "let go", "log in", "log out", "look at", "look for",
    "look into", "look up", "make up", "move on", "pick up", "point out",
    "pull up", "push back", "put in", "put on", "put out", "ramp up",
    "reach out", "roll out", "run into", "send out", "set out", "set up",
    "show up", "shut down", "sort out", "spin up", "split up", "start up",
    "stick to", "sum up", "switch off", "switch on", "take off", "take out",
    "tear down", "throw away", "try out", "turn off", "turn on", "turn up",
    "use up", "wipe out", "work out", "write down",
]

# Irregular past participles for the compound-tense and passive checks.
IRREGULAR_PP = (
    "been|done|gone|made|seen|written|read|put|set|kept|found|given|taken|"
    "come|become|begun|built|brought|bought|caught|chosen|driven|eaten|"
    "fallen|felt|held|known|left|lost|met|paid|run|said|sent|shown|shut|"
    "sold|spent|stood|taught|told|thought|understood|won|got|gotten|"
    "broken|drawn|grown|hidden|laid|led|lent|meant|risen|sat|"
    "slept|spoken|stolen|struck|sworn|torn|worn|withdrawn"
)
# \w{3,}ed, not \w+ed: otherwise "is red" reads as a passive construction.
PP = r"(?:" + IRREGULAR_PP + r"|\w{3,}ed)"

RE_COMPOUND = re.compile(
    r"\b(have|has|had|having)\s+(?:\w+ly\s+)?(" + PP + r")\b", re.I)
RE_PASSIVE = re.compile(
    r"\b(am|is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(" + PP + r")\b", re.I)
RE_ING_VERB = re.compile(
    r"\b(am|is|are|was|were|be|been|being|by|for|after|before|while|when)\s+"
    r"(\w+ing)\b", re.I)
RE_SEMICOLON = re.compile(r";")

# Words that are never part of a noun cluster. A run of four or more words
# containing none of these is probably a noun pile.
#
# Without a part-of-speech tagger this list is the only thing separating
# "coding agent session record" (a real fault) from "Three groups read
# technical English" (an ordinary sentence). Verbs and quantifiers matter
# most here, so the list leans heavily on them. When the checker reports a
# cluster that is plainly a normal sentence, add the offending verb here.
FUNCTION_WORDS = set("""
a an the and or but nor so yet for of to in on at by with from into onto upon
as if then than that this these those it its is are was were be been being am
you your we our they their he she his her i me my us them who whom which what
when where why how not no all any each every some most more less few many much
do does did done can could will would shall should may might must have has had
if because while during before after above below over under again further once
here there both other same such only own too very just about against between
through within without along across behind beyond plus minus also however
one two three four five six seven eight nine ten first second third next last
use uses used using make makes made give gives gave given take takes took
show shows showed shown need needs needed want wants wanted get gets got
read reads carry carries carried contain contains cannot test tests tested
start starts started put puts keep keeps kept write writes wrote written
replace replaces define defines break breaks remove removes say says said
run runs ran find finds found know knows knew see sees saw come comes came
work works worked call calls called try tries tried ask asks asked
apply applies applied choose chooses chose lose loses lost mean means meant
tell tells told think thinks send sends sent set sets become becomes became
report reports reported explain explains explained obey obeys obeyed
return returns returned hold holds held exist exists existed null true false
appear appears appeared compare compares compared open opens opened
stay stays stayed describe describes described build builds built
ship ships shipped prove proves proved record records recorded
""".split())

MD_FENCE = re.compile(r"^\s*```")
MD_INLINE_CODE = re.compile(r"`[^`]*`")
MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
MD_HEADING = re.compile(r"^\s{0,3}#{1,6}\s")
MD_LIST = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
MD_TABLE = re.compile(r"^\s*\|")
URL = re.compile(r"https?://\S+")


class Finding(object):
    def __init__(self, line, rule, message, span=""):
        self.line = line
        self.rule = rule
        self.message = message
        self.span = span

    def render(self, path):
        tail = "  ->  " + self.span if self.span else ""
        return "%s:%d  [%s] %s%s" % (path, self.line, self.rule,
                                     self.message, tail)


def build_blocks(text):
    """Group markdown into (start_line, kind, joined_text) blocks.

    Joining matters more than it looks. Most markdown is hard-wrapped, so a
    single sentence often spans three lines. Checking line by line would
    split that sentence into three fragments, count it three times against
    the paragraph limit, and measure each fragment's length instead of the
    sentence's. So rebuild the paragraph first, then measure.

    kind is "prose" or "list". Lists are tracked separately because STE asks
    writers to use vertical lists. Counting each item against the
    six-sentence paragraph limit would punish the thing the standard wants.
    """
    blocks = []
    cur_lines, cur_kind, cur_start = [], None, None
    in_fence = False

    def flush():
        if cur_lines:
            blocks.append((cur_start, cur_kind, " ".join(cur_lines).strip()))

    for i, raw in enumerate(text.splitlines(), start=1):
        if MD_FENCE.match(raw):
            in_fence = not in_fence
            flush()
            cur_lines, cur_kind, cur_start = [], None, None
            continue
        if in_fence or MD_TABLE.match(raw):
            continue

        if not raw.strip() or MD_HEADING.match(raw):
            flush()
            cur_lines, cur_kind, cur_start = [], None, None
            continue

        line = MD_INLINE_CODE.sub(" CODE ", raw)
        line = MD_LINK.sub(r"\1", line)
        line = URL.sub(" URL ", line)

        if MD_LIST.match(raw):
            # Each bullet is its own block, so one long bullet cannot hide
            # inside a neighbour.
            flush()
            cur_lines, cur_kind, cur_start = [MD_LIST.sub("", line).strip()], "list", i
        elif cur_kind is None:
            cur_lines, cur_kind, cur_start = [line.strip()], "prose", i
        else:
            cur_lines.append(line.strip())

    flush()
    return blocks


def blank_quotes(sentence):
    """Blank out quoted spans.

    A document about STE quotes its own counter-examples ("have received").
    Flagging a fault that the text is explaining is noise, not a finding.
    """
    return re.sub(r'"[^"]*"', ' "QUOTED" ', sentence)


def split_sentences(line):
    """Split on terminal punctuation. Protect decimals and abbreviations."""
    guarded = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", line)
    guarded = re.sub(r"\b(e\.g|i\.e|etc|vs|Mr|Dr|No)\.", r"\1<DOT>", guarded)
    parts = re.split(r"(?<=[.!?])\s+", guarded)
    return [p.replace("<DOT>", ".").strip() for p in parts if p.strip()]


def word_count(sentence):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-/]*", sentence))


def find_noun_clusters(sentence):
    # Punctuation ends a run. "sessions, flows, memory, analytics" is a list,
    # not a noun cluster, and only the commas tell us so.
    tokens = re.findall(r"[A-Za-z][A-Za-z\-]*|[,;:()\[\]/]", sentence)
    runs = []
    current = []
    for tok in tokens:
        if not tok[0].isalpha():
            if len(current) >= 4:
                runs.append(" ".join(current))
            current = []
            continue
        if tok.lower() in FUNCTION_WORDS or len(tok) < 3:
            if len(current) >= 4:
                runs.append(" ".join(current))
            current = []
        else:
            current.append(tok)
    if len(current) >= 4:
        runs.append(" ".join(current))
    # A proper name is not a noun cluster. "AECMA Simplified English Guide"
    # is one thing with one name, so the reader has nothing to disentangle.
    return [r for r in runs if not all(w[0].isupper() for w in r.split())]


def check_text(text, max_words, mode):
    findings = []

    for lineno, kind, block in build_blocks(text):
        sentences = split_sentences(block)

        # Vertical lists are what STE asks for, so their items do not count
        # against the six-sentence paragraph limit.
        if kind == "prose" and len(sentences) > MAX_SENTENCES_PER_PARA:
            findings.append(Finding(
                lineno, "PARA",
                "Paragraph has %d sentences. The limit is %d."
                % (len(sentences), MAX_SENTENCES_PER_PARA)))

        if RE_SEMICOLON.search(block):
            findings.append(Finding(
                lineno, "SEMICOLON",
                "Semicolon. STE does not permit it. Write two sentences."))

        for sentence in sentences:
            quoted_blanked = blank_quotes(sentence)

            n = word_count(sentence)
            if n > max_words:
                preview = sentence[:70] + ("..." if len(sentence) > 70 else "")
                findings.append(Finding(
                    lineno, "LENGTH",
                    "Sentence has %d words. The %s limit is %d."
                    % (n, mode, max_words), preview))

            for m in RE_COMPOUND.finditer(quoted_blanked):
                findings.append(Finding(
                    lineno, "TENSE",
                    "Compound tense. Use the simple past.", m.group(0)))

            for m in RE_ING_VERB.finditer(sentence):
                findings.append(Finding(
                    lineno, "ING",
                    "The -ing form as a verb. Use a simple tense. (heuristic)",
                    m.group(0)))

            for m in RE_PASSIVE.finditer(sentence):
                findings.append(Finding(
                    lineno, "VOICE",
                    "Possible passive voice. Name the actor. (heuristic)",
                    m.group(0)))

            low = " " + quoted_blanked.lower() + " "
            for pv in PHRASAL_VERBS:
                if (" " + pv + " ") in low:
                    findings.append(Finding(
                        lineno, "PHRASAL",
                        "Phrasal verb. Use one approved verb.", pv))

            for cluster in find_noun_clusters(sentence):
                findings.append(Finding(
                    lineno, "CLUSTER",
                    "Possible noun cluster longer than 3 words. (heuristic)",
                    cluster))

    return findings


def main():
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="Files to check. Use - for stdin.")
    ap.add_argument("--mode", choices=["strict", "descriptive"],
                    default="descriptive",
                    help="strict = 20-word limit (procedures). "
                         "descriptive = 25-word limit (default).")
    ap.add_argument("--quiet", action="store_true", help="Print counts only.")
    args = ap.parse_args()

    max_words = (PROCEDURAL_MAX_WORDS if args.mode == "strict"
                 else DESCRIPTIVE_MAX_WORDS)

    total = 0
    for path in args.files:
        if path == "-":
            text = sys.stdin.read()
            label = "<stdin>"
        else:
            fh = open(path, "r", encoding="utf-8")
            text = fh.read()
            fh.close()
            label = path

        findings = check_text(text, max_words, args.mode)
        total += len(findings)

        if not args.quiet:
            for f in sorted(findings, key=lambda x: (x.line, x.rule)):
                print(f.render(label))

        by_rule = {}
        for f in findings:
            by_rule[f.rule] = by_rule.get(f.rule, 0) + 1
        summary = ", ".join("%s=%d" % kv for kv in sorted(by_rule.items()))
        print("\n%s: %d finding(s) [mode=%s, limit=%d words]%s"
              % (label, len(findings), args.mode, max_words,
                 "  (" + summary + ")" if summary else ""))

    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
