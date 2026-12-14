#!/usr/bin/env python3
"""R6 user-friendly output tests: TS26–TS30 (functional) + TS37 (differential).

Rubric R6 automated = 15 marks (the human 5 marks are fed by the transcript
of the example run: this script stores it in its `transcript_v1` top-level
field — NOTE nothing reads that key back today, because vpl_report.py
captures a transcript of its own instead; see _transcript() there).

TS37 carries no marks: it diffs the stdout against a reference transcript
built from the documented spec and routes discrepancies to the R6 items.
"""

# C++: `import re` / `import sys` load two standard modules, like
# #include <regex> and <iostream>: nothing is injected into this file's
# namespace, every function of a module is reached through its name with a
# dot (re.search, sys.stderr).  re = regular expressions (std::regex),
# sys = interpreter details (sys.argv, sys.stdout, sys.exit).
# `import vpl_common as vc` is a NAMESPACE ALIAS: our own helper module is
# loaded under the short name vc, so the calls read vc.row(...),
# vc.build(...) instead of vpl_common.row(...) — the same trick as
# namespace vc = vpl_common; in C++.
import re
import sys

import vpl_common as vc

# The five documented result words in full spelling, used for plain-text
# searches over the whole stdout (TS26, TS29, TS37).
# C++: const std::vector<std::string> LABELS = {...}; a module-level list
# (a std::vector<std::string>) shared by every function in this file.
# NOTE: TS27/TS28 use their own shorter list ["som", ..., "gem"] instead,
# because that is what vc.find_pairs() keys its results on.
LABELS = ["som", "produk", "deel", "mod", "gemiddeld"]


def _stdout_v1(exe, args):
    """Stdout of the V1 run — graded even if the run later faulted (partial
    output is real evidence; the fault is penalised by TS22/TS38, not here).
    Returns None only when nothing was produced (timeout before output).

    Parameters:
      exe:  path of the linked program (from vc.build()).
      args: parsed command line; only args.timeout (float seconds) is used.

    Returns:
      str  — the program's complete stdout for vector V1, or
      None — when stdout was empty (run produced no output at all).

    Purpose: every TS in this file grades the SAME transcript, so it is
    captured once per test by this helper instead of at four call sites.
    """
    res = vc.run_program(exe, vc.vector_stdin(vc.VECTORS["V1"]),
                         timeout=args.timeout)
    # Conditional expression (C++ ternary): res["stdout"] if that string is
    # non-empty, else None.  An empty string is FALSY in Python (0, "",
    # [], {}, None are all false), so `if res["stdout"]` tests "not empty".
    return res["stdout"] if res["stdout"] else None


def ts26(exe, args):
    """All five labels present, case-insensitive (R6a, 3 marks).

    1 mark is lost per missing label (max(0, 3 - number_missing)).

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (args.timeout used by the V1 run).

    Returns:
      dict — one result row (keys ts/sub_item/awarded/max/status/detail plus
             `missing`, the list of label words not found), see vc.row().
    """
    out = _stdout_v1(exe, args)
    # `x is None` is C++'s `x == nullptr` (it tests identity, not equality;
    # there is only ever one None object).
    if out is None:
        return vc.row("TS26", "R6a", 0, 3, "fail", "no output produced")
    # A label counts only as the START of a word, never as a substring
    # buried inside another word: the old plain-substring test accepted
    # "gedeel deur C" as the label "Deel", while TS27 (word-start rule)
    # reported the same label as missing.  One rule for all three tests.
    # The pattern is built with `%` string formatting (printf): "%s" is
    # replaced by the current label word, one pattern per label.
    #   (?<![A-Za-z])  negative LOOKBEHIND (std::regex: (?<!...)): the match
    #                  must NOT be preceded by a letter, i.e. it sits at a
    #                  word start — "som" inside "somer" does not count, and
    #                  because digits are no letters a label glued to the
    #                  previous value ("15Produk") still matches.
    #   re.IGNORECASE  case-insensitive, like std::regex::icase.
    # re.search returns the first match object anywhere in the text (like
    # std::regex_search) or None when there is none; "not re.search(...)" is
    # therefore "label absent".
    missing = []
    for l in LABELS:                      # the documented words, see above
        if not re.search(r"(?<![A-Za-z])%s" % l, out, re.IGNORECASE):
            missing.append(l)             # list.append = vector.push_back
    # max(a, b) = the larger of the two.  With all five labels missing the
    # sum would be 3 - 5 = -2, so max(0, ...) clamps the mark to [0, 3].
    awarded = max(0, 3 - len(missing))    # len() = .size()
    # Nested conditional expressions ("a if c else b" = C++'s c ? a : b):
    # full credit -> "pass", some -> "partial", none -> "fail".
    status = "pass" if awarded == 3 else ("partial" if awarded else "fail")
    # ", ".join(list) glues the strings with ", " between them (the C++
    # idiom would be an ostringstream loop); `", ".join(x) if c else y` is the
    # ternary again.  The trailing `missing=missing` is an EXTRA KEYWORD
    # argument: vc.row(..., **extra) puts it into the row dict as its own
    # key, so the feedback code can list exactly which labels were absent.
    return vc.row("TS26", "R6a", awarded, 3, status,
                  "all labels present" if not missing
                  else "missing labels: " + ", ".join(missing),
                  missing=missing)


def ts27(exe, args):
    """The five result labels appear in documented order (R6b, 4 marks).

    STRUCTURAL ONLY (evidence E21): the VALUES are not checked here —
    wrong values are charged under R2–R5.  The old version demanded the
    five correct values, so every R4/R5 formula error also failed this
    order check and the feedback then claimed the order was wrong.

    Scoring (agreed with the marker after the cohort run — a wording
    mistake is charged ONCE, in TS26):
        4 = all five labels found in order (Som -> Produk -> Deel antwoord
            -> Modulus -> Gemiddeld)
        2 = all five present but reordered, OR some labels missing while
            the ones that ARE present keep the documented relative order
        0 = some labels missing and the present ones out of order

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (args.timeout used by the V1 run).

    Returns:
      dict — one result row; extra keys `order` (labels in printed order)
             and `missing` (labels absent) feed the feedback text.
    """
    out = _stdout_v1(exe, args)
    # `is None` = C++'s == nullptr (see TS26).
    if out is None:
        return vc.row("TS27", "R6b", 0, 4, "fail", "no output produced")
    # Positions come from the same find_pairs() scan as TS26/TS28: label
    # words "som|produk|deel|mod|gem" prefixed (so "Modulus" counts for
    # "mod", "Gemiddeld" for "gem") and never matched mid-word, because
    # fused output glues a label to the previous value ("15Produk") and \b
    # would treat digits as word characters.
    # NOTE the short words here: vc.find_pairs() keys everything on
    # vc.KEYS = [som, produk, deel, mod, gem] ("gem", not "gemiddeld"),
    # so this list must match those keys to find them in `pos`.
    words = ["som", "produk", "deel", "mod", "gem"]
    # TUPLE UNPACKING (C++ structured bindings: auto [a, b, c] = f();):
    # find_pairs() returns three values; the two underscores are throwaway
    # names for the parts we do not need here (pairs and per-line loads).
    _, _, pos = vc.find_pairs(out)
    # List comprehensions (each is a for loop collapsed into an
    # expression): [elem for x in container if condition].
    missing = [w for w in words if w not in pos]   # `in` on a dict tests the
    present = [w for w in words if w in pos]       # KEYS, not the values
    # labels as actually printed, left to right (positions from find_pairs).
    # sorted() returns a NEW list (the original is untouched, unlike
    # std::vector::sort); key=lambda w: pos[w] is a projection like
    # std::sort(v.begin(), v.end(), [&](auto&w){ return pos[w]; }).
    order = sorted(present, key=lambda w: pos[w])
    if not missing:
        # List equality compares element by element in order (like
        # operator== on std::vector).
        if order == words:
            return vc.row("TS27", "R6b", 4, 4, "pass",
                          "labels in documented order", order=order)
        return vc.row("TS27", "R6b", 2, 4, "partial",
                      "labels present but out of order: " + " -> ".join(order),
                      order=order, missing=missing)
    # Some labels are missing: TS26 charges their absence; here we only
    # ask whether the present ones keep the documented relative order.
    # At least two labels are needed for "order" to mean anything (one
    # label is trivially in order).
    # `order == present`: order was sorted by printed position, present was
    # built in documented order, so the two lists agree exactly when the
    # labels that ARE printed keep their documented relative order.
    if len(present) >= 2 and order == present:
        return vc.row("TS27", "R6b", 2, 4, "partial",
                      "missing: " + ", ".join(missing)
                      + " (remaining labels in documented order)",
                      order=order, missing=missing)
    return vc.row("TS27", "R6b", 0, 4, "fail",
                  "missing: " + ", ".join(missing)
                  + " (remaining labels out of order: "
                  + " -> ".join(order) + ")",
                  order=order, missing=missing)


def ts28(exe, args):
    """Each label is immediately followed by its own value, one pair per
    line (R6c, 3 marks).

    STRUCTURAL ONLY (evidence E22): values are not checked here.

    Scoring (agreed with the marker after the cohort run — a wording
    mistake is charged ONCE, in TS26; here we grade the pairing that can
    be established):
        3 = five distinct label:value pairs, no line carries more than one
        2 = 3 or 4 of the five labels pairable, layout clean
        1 = all five pairable but fused (several pairs share a line), or
            only 1–2 labels pairable, or fewer paired AND the lines fused
            (fused layout never earns more than 1)
        0 = no label pairs with a value at all

    Uses vc.find_pairs(): separator-aware attribution (value after ':' or
    '=', or on the next line) with per-line load counting.  Two labels
    claiming the SAME integer on one line ("Modulus van die deel (AB/C):
    4" — "deel" is descriptive text inside the modulus label) count as ONE
    pair on that line, so documented label wording never reads as fusion.

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (args.timeout used by the V1 run).

    Returns:
      dict — one result row; extra keys `paired` (labels that got a value)
             and `missing` (labels that never paired) feed the feedback.
    """
    out = _stdout_v1(exe, args)
    if out is None:
        return vc.row("TS28", "R6c", 0, 3, "fail", "no output produced")
    # The short key words of vc.KEYS (see TS27): these are the keys that
    # find_pairs() puts into `pairs`, so the membership test below asks
    # "did this label get paired with a value?"
    words = ["som", "produk", "deel", "mod", "gem"]
    # Tuple unpacking (auto [pairs, loads, pos] = ...): `pairs` is a dict
    # {label_word: value}, `loads` is a list of ints, one per output line,
    # counting how many DISTINCT values the labels on that line claim.
    pairs, loads, _ = vc.find_pairs(out)
    n_paired = len(pairs)
    # The labels that did NOT get a value: a dict knows its keys, so
    # `w not in pairs` is a key lookup (std::map::find(w) == end()).
    # These are reported to the student under the row key `missing`.
    unpaired = [w for w in words if w not in pairs]     # for the feedback
    # Most label:value pairs sharing ONE output line (0 = every pair on its
    # own line).  `max(loads) if loads else 0` is the ternary again: an
    # empty loads list has no maximum, so guard it with 0.
    # NB `loads` has one entry per line, so its max is >= 1 whenever any
    # pairing happened at all.
    fused = max(loads) if loads else 0   # most label:value pairs on one line
    if n_paired == 5:
        if fused <= 1:
            return vc.row("TS28", "R6c", 3, 3, "pass",
                          "5 label:value pairs, one per line",
                          paired=sorted(pairs), missing=unpaired)
        # All five pair but share lines: only the layout is wrong here,
        # hence 1 of 3.  `sorted(dict)` iterates the dict's KEYS and returns
        # them as a new sorted list (C++: std::vector<std::string> of the
        # map's keys, sorted), i.e. the list of paired label words.
        # `missing=[]` because every label did pair.
        return vc.row("TS28", "R6c", 1, 3, "partial",
                      "pairing holds but lines fused (%d pairs on a shared "
                      "line)" % fused, paired=sorted(pairs), missing=[])
    # Some labels never pair — TS26 charged their absence, so grade the
    # pairing we can establish (bands: >=3 pairable = 2, >=1 = 1, none = 0).
    # C++: else-if chain, spelled `elif` in Python.
    if n_paired >= 3:
        awarded = 2
    elif n_paired >= 1:
        awarded = 1
    else:
        awarded = 0
    if fused > 1:
        # min(a, b) = the smaller of the two: a layout that crams several
        # pairs onto one line can never earn more than 1 mark.
        awarded = min(awarded, 1)    # crammed layout never beats 1
    # `"partial" if awarded else "fail"`: the int is also a truth value
    # (0 is false), so any credit at all -> partial, zero -> fail.
    # `%d` / `%s` are printf-style placeholders filled in by the tuple.
    return vc.row("TS28", "R6c", awarded, 3,
                  "partial" if awarded else "fail",
                  "label:value pairs unpairable (%d/5 labels paired)"
                  % n_paired, paired=sorted(pairs), missing=unpaired)


def ts29(exe, args):
    """Each of the five results printed exactly once (R6d, 3 marks).

    Counts per documented label word: a label that never occurs costs a
    mark; a label occurring twice or more is listed as repeated, and only
    the third and later repeated words cost a mark (the first two are
    forgiven — e.g. "Modulus van die deel" plus the "Deel antwoord: 4" line
    prints the short word "deel" twice without that being a defect).

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (args.timeout used by the V1 run).

    Returns:
      dict — one result row; extra keys `missing` (labels never printed)
             and `repeated` ("word xN" strings for labels printed twice
             or more).
    """
    out = _stdout_v1(exe, args)
    if out is None:
        return vc.row("TS29", "R6d", 0, 3, "fail", "no output produced")
    # parse_results() returns two values (tuple unpacking) and this test
    # uses NEITHER of them: `pairs` (the label->value dict) is bound here
    # and never read again below; the counts are done on the label words
    # instead.  The call is pure, so it is dead but harmless — left as-is.
    _, pairs = vc.parse_results(out)
    # omissions: a documented label word that never occurs in the output.
    # re.search(..., re.I) = case-insensitive search for the plain word
    # (no lookbehind here, unlike TS26: this only asks "does the word occur
    # at all"); re.I is the short spelling of re.IGNORECASE.
    missing = [l for l in LABELS if not re.search(l, out, re.I)]
    # duplication: a value like 4 appears as both deel and mod — count label hits
    # re.findall(pattern, text, re.I) returns a LIST of every matched
    # string (like std::sregex_iterator collecting into a vector), so len()
    # is the number of times the label word occurs in the whole output.
    dup_hits = []
    for l in LABELS:
        n = len(re.findall(l, out, re.I))
        if n > 1:                      # the word occurs more than once
            dup_hits.append("%s x%d" % (l, n))   # % formatting: "som x2"
    # 1 mark off per missing label, plus 1 off per repeated label beyond
    # the first two; max(0, ...) keeps the result inside [0, 3].
    awarded = max(0, 3 - len(missing) - max(0, len(dup_hits) - 2))
    detail = []                        # std::vector<std::string> of text parts
    if missing:                         # a non-empty list is truthy
        detail.append("omitted: " + ", ".join(missing))
    if dup_hits:
        detail.append("repeated labels: " + ", ".join(dup_hits))
    # `"; ".join(detail) if detail else "..."` = ternary: one message for
    # the empty detail list (join would give ""), the joined parts otherwise.
    return vc.row("TS29", "R6d", awarded, 3,
                  "pass" if awarded == 3 else ("partial" if awarded else "fail"),
                  "; ".join(detail) if detail else "all five printed exactly once",
                  missing=missing, repeated=dup_hits)


def ts30(exe, args):
    """Integer formatting, no decimals/rounding artefacts (R6e, 2 marks).

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (args.timeout used by the V1 run).

    Returns:
      dict — one result row; extra key `artefacts` is the list of every
             "digits.digits" token found (at most the first five are
             quoted in the detail text).
    """
    out = _stdout_v1(exe, args)
    if out is None:
        return vc.row("TS30", "R6e", 0, 2, "fail", "no output produced")
    # A "decimal artefact": one or more digits, a LITERAL dot (the backslash
    # escapes it — in regex "." alone means "any character"), then digits —
    # i.e. a number such as 4.666667 in the output.  re.findall returns all
    # matches as a list of strings (there is no capturing group, so the whole
    # matches are returned).
    bad = re.findall(r"\d+\.\d+", out)
    # `\d` is the digit character class [0-9]; `not bad` is truthiness: an
    # empty list is false, so ok == "no artefact found".
    ok = not bad
    # Two-element list slice `bad[:5]`: like substr(0, 5) — from the start up
    # to (not including) element 5, so the message lists at most 5 artefacts.
    return vc.row("TS30", "R6e", 2 if ok else 0, 2,
                  "pass" if ok else "fail",
                  "integer formatting throughout" if ok
                  else "decimal artefacts: " + ", ".join(bad[:5]),
                  artefacts=bad)


def ts37(exe, args):
    """Differential cross-check vs reference transcript (routing, no marks).

    Reference = the documented spec expectation for V1: five label:value pairs,
    in order, one per line. Differences are reported per R6 item but the marks
    are awarded by TS26-TS30 themselves.

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (args.timeout used by the V1 run).

    Returns:
      list[dict] — THREE result rows (R6 + the two human checklist items
                   H6a/H6b), all with max = 0, i.e. carrying no marks; a
                   `diff` key on the R6 row lists what differed.
    """
    out = _stdout_v1(exe, args)
    # zip() walks two sequences in parallel (C++: std::inner_product style
    # loop) and dict() turns the pairs into a map {label: expected_value}.
    # NOTE: `ref_pairs` is never read again below — the comparison uses
    # vc.expected_list("V1") directly (see the line marked DEAD).
    ref_pairs = dict(zip(["som", "produk", "deel", "mod", "gemiddeld"],
                         vc.expected_list("V1")))
    rows = []                          # the list of rows this test returns
    if out is None:
        rows.append(vc.row("TS37", "R6", 0, 0, "fail", "no output produced"))
        rows.append(vc.row("TS37", "H6a", 0, 0, "flag", "no transcript available"))
        rows.append(vc.row("TS37", "H6b", 0, 0, "flag", "no transcript available"))
        return rows                    # list.append = push_back
    # DEAD: the `ref_pairs` dict built above is never read anywhere in this
    # function (see the note at its definition); the values actually compared
    # are the list from parse_results() (numbers in documented order, or None
    # when no five numbers could be read) against the five expected numbers.
    got_pairs, _ = vc.parse_results(out)
    diff = []                          # strings describing each difference
    # List inequality compares element by element; None (parse failed)
    # compares unequal to any list, so an unparseable output counts as a
    # difference.
    if got_pairs != vc.expected_list("V1"):
        diff.append("value/pairing differences vs reference")
    for l in LABELS:
        if not re.search(l, out, re.I):
            diff.append("missing label: " + l)
    # status "fail"/"pass" here is only a label for the report: max = 0, so
    # this row awards nothing either way (TS26-TS30 own the marks).
    # `"; ".join(diff) if diff else "..."` = ternary again.
    rows.append(vc.row("TS37", "R6", 0, 0,
                       "fail" if diff else "pass",
                       "; ".join(diff) if diff else
                       "matches reference transcript shape",
                       diff=diff))
    # feed the human checklist with the transcript in hand
    rows.append(vc.row("TS37", "H6a", 0, 0, "flag",
                       "check prompt/label wording in transcript"))
    rows.append(vc.row("TS37", "H6b", 0, 0, "flag",
                       "check overall user-friendliness in transcript"))
    return rows


# The test table: TS id -> (function, rubric sub-item, maximum marks).
# C++: const std::map<std::string, std::tuple<TestFn, std::string, int>>;
# the value is a TUPLE (like a tiny struct of three members) and the loop
# in main() unpacks it.  TS37 has max = 0: it reports observations only.
TESTS = {
    "TS26": (ts26, "R6a", 3),
    "TS27": (ts27, "R6b", 4),
    "TS28": (ts28, "R6c", 3),
    "TS29": (ts29, "R6d", 3),
    "TS30": (ts30, "R6e", 2),
    "TS37": (ts37, "R6/H6", 0),
}


def main():
    """Build the submission, run every test on vector V1, emit the JSON rows.

    Parameters: none (the command line is read from sys.argv via argparse).

    Returns:
      int — process exit status: 1 when the build failed, otherwise None
            (falling off the end of a Python function returns None, and
            sys.exit(None) means exit status 0, i.e. success).
    """
    # vc.common_parser() returns an argparse.ArgumentParser already set up
    # with the common position argument `submission` and the flags
    # --support / --ts / --timeout; parse_args() reads sys.argv (C++:
    # std::argv) and returns a namespace object, so args.submission etc.
    ap = vc.common_parser("R6 output quality (TS26-TS30, TS37)")
    args = ap.parse_args()

    # nasm + ld (see vc.build): the result dict is read with `bi["key"]`
    # (C++: map::operator[] / .at(), here never inserting).
    bi = vc.build(args.submission, args.support)
    if not bi["ok"]:
        # Build failed: every marked test becomes a "not_run" row at 0.
        # The list comprehension runs TESTS.items() (key, value pairs) with
        # NESTED TUPLE UNPACKING in the for clause: `ts` takes the key,
        # `(fn, sub, mx)` the three tuple members; `fn` is unused.
        # TS37 is excluded (the `if` filter): it can only diff a transcript
        # that the program never produced, and it carries no marks anyway.
        vc.emit("ts_r6_output.py",
                vc.not_run_rows("ts_r6_output.py",
                                [(ts, sub, mx) for ts, (fn, sub, mx)
                                 in TESTS.items() if ts != "TS37"],
                                "build failed at stage: %s" % bi["stage"]),
                build_info=bi)
        # 1 = "something went wrong" exit status (sys.exit below).
        return 1

    rows = []                          # every test appends its result rows here
    for fn, _, _ in TESTS.values():    # unpack the 3-tuple, ignore 2 and 3
        r = fn(bi["exe"], args)        # a test returns one dict OR a list of them
        # A list can be added wholesale with list.extend (= vector::insert);
        # a single dict is wrapped in a one-element list first, so both kinds
        # of test fit the same call.  isinstance(x, list) is C++'s
        # dynamic_cast / std::holds_alternative test on the return type.
        rows.extend(r if isinstance(r, list) else [r])

    # attach the V1 transcript for the human checklist items
    transcript = _stdout_v1(bi["exe"], args)
    # Honour a --ts TS27 filter: keep only the wanted rows (returns the
    # same list unfiltered when no filter was given).
    rows = vc.filter_rows(rows, args.ts)
    # emit() prints the JSON document on stdout and a summary on stderr;
    # extra= adds top-level keys to that document ("transcript_v1").
    vc.emit("ts_r6_output.py", rows, build_info=bi,
            extra={"transcript_v1": transcript})


# Entry point: `__name__` is the module's name, which is "__main__" only
# when this file is started as a program (python3 ts_r6_output.py) and NOT
# when it is imported by another module — so this block runs iff the file
# is the program being executed.
# sys.exit(status) raises SystemExit with that status: 0 = success,
# 1 = failure; passing main()'s return value passes 1 or None (= 0).
if __name__ == "__main__":
    sys.exit(main())
