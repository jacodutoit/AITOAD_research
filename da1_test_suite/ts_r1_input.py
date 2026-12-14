#!/usr/bin/env python3
"""R1 input-handling tests: TS10–TS13 (functional + static) + TS31–TS33 (perturbation).

Rubric R1 total automated = 10 marks (R1a is covered by ts_static.py TS05).

EVIDENCE MODEL — input-proximal only (rewritten after the R1 cascade bug,
see 08.AI_test_generation.md validation findings):

    TS10 (R1b, 2)  three input prompts appear, in order        [dynamic]
    TS11 (R1c, 3)  output responds to different inputs         [dynamic]
    TS12 (R1d, 2)  eax captured after EVERY input call         [static]
    TS13 (R1e, 1)  those captures are full 32-bit              [static]
    TS31 (0)       trailing stdin data leaves output equal     [defence]
    TS32 (0)       framework flag (IO.inc newline limit)       [flag, no deduction]
    TS33 (0)       stdin line layout leaves output equal       [defence]

No result value (Som/Produk/Deel/Modulus/Gemiddeld) is ever compared to the
specification in this file.  That was the old bug: TS10–TS13/TS31/TS33 all
matched the full five-value list, so a wrong Modulus formula silently failed
every input test and the feedback then blamed the input handling.

Defence rules (07.Test_specifications.md section 5, note 1, amended):
    * pass   = the perturbed run behaves exactly like the baseline run;
    * fail   = the perturbation genuinely changed the output
               (the harness zeroes the rubric item named in the row);
    * skip   = a run crashed/timed out, or there was no output to compare.
               "Not evidenced": a crash does NOT prove the property was
               violated, and the fault itself is already charged by
               TS38 (and TS20 for the division vectors).  Skip rows carry
               max=0, never zero a rubric item, and render as an
               informational note in the feedback.
"""

# ---------------------------------------------------------------------------
# How to read this file (Python explained in C++ terms)
# ---------------------------------------------------------------------------
# * Line 1 (#!...) is the "shebang": it tells a Unix shell which interpreter
#   to use when the file is executed directly.  It is otherwise a comment.
# * A .py file is a module (roughly one translation unit) AND the program:
#   the last two lines call main() when the file is run as a script.
# * There are no braces.  INDENTATION is the block structure: the indented
#   lines below a line ending in ":" belong to that def/if/for/try/with.
# * There are no type declarations.  A variable is only a NAME bound to an
#   object (like `auto` that may later be re-bound to another type).
# * A "row" is one test result: a dict (hash map with string keys that keeps
#   insertion order), built by vc.row().  Think of
#       struct Row { string ts, sub_item, status, detail;   // "TS10", "R1b"
#                    double awarded, max;                   // marks
#                    /* optional extra fields */ };
#   It is written {key: value, ...}, read with row["ts"].
# * Each tsNN() function below runs one test and returns its row.  main()
#   runs them all and hands the rows to vc.emit(), which prints them as JSON
#   on stdout (read by the harness) and a human summary on stderr.

# import loads another module and binds its name here -- roughly a
# #include, but nothing is textually included (the module is loaded once).
# Unlike "using namespace", the names do NOT come into scope unqualified:
# they are reached through the module name, re.search(...) (cf.
# std::regex_search), sys.exit(...) (cf. std::exit).
import re
import sys

# "import x as y" is a namespace alias:  namespace vc = vpl_common;
# vpl_common.py (same folder) holds the shared build / run / parse helpers.
import vpl_common as vc


# def introduces a function; parameter and return types are not declared.
# The body is the indented block after the ":".  A leading underscore in a
# name means "private to this module" by convention (anonymous namespace).
def _run(exe, stdin, args):
    """Run the built program once with the given stdin text.

    Parameters:
      exe   : path of the linked executable produced by vc.build()
      stdin : text piped to the program's standard input.  Usually
              "A B C\n" (one line, newline-terminated), but the perturbation
              tests deliberately pass something else: five numbers (ts31),
              no trailing newline (ts32) or three lines (ts33).
      args  : parsed command line; an object with the attributes
              .submission, .support, .ts and .timeout
    Returns:
      dict with keys "stdout" and "stderr" (str), "exit_code" (int, None when
      the process was killed by a signal), "signal" (POSIX signal number or
      None; 8 = SIGFPE, the division-by-zero signal) and "timed_out" (bool).
      exit_code and signal are both None after a timeout.
    """
    # timeout=... is a KEYWORD argument (a named argument; C++ has no
    # equivalent) -- the call does not depend on parameter order.
    return vc.run_program(exe, stdin, timeout=args.timeout)


# ---------------------------------------------------------------------------
# TS10 — three prompts, in order (dynamic)
# ---------------------------------------------------------------------------
# Everything printed BEFORE the first result label is prompt territory: a
# program reads A, B, C first and only then prints Som/Produk/... .  The old
# version looked for standalone A/B/C letters in the WHOLE output with an
# "in" window — but a large part of the cohort writes prompts without any
# letter at all ("Voer 'n positiewe heelgetal in.", "Voer n waarde in:",
# "Verskaf 'n heelgetal:") and was failed with "prompts missing: A, B, C"
# although three perfectly good prompts stood there.


# vc.first_result_pos(out) = character offset of the first result label
# (som/produk/deel/mod/gem, any case) or -1 when the output has no labels.
def _prompt_prefix(out):
    """Text before the first result label; falls back to the first integer
    (unlabelled results) and finally to the whole output.

    Parameters:
      out : complete stdout of one run
    Returns:
      str -- the part of the output printed before the results
    """
    cut = vc.first_result_pos(out)
    if cut < 0:
        m = _INT_TOKEN.search(out)
        # "a if cond else b" is the conditional (ternary) operator.  A match
        # object is truthy and None is falsy, so this reads
        #     cut = m ? m.start() : len(out);
        # (len(out) makes the slice below return the whole string).
        cut = m.start() if m else len(out)
    # Slicing s[:cut] is substr(0, cut): from the start, end index exclusive.
    return out[:cut]


# re.compile() builds the compiled regex ONCE, like constructing a std::regex
# and storing it in a module constant (UPPER_CASE name by convention).  It is
# defined after the function above that uses it: legal, because a global name
# is looked up when the function RUNS, not when it is defined.
# r"..." is a raw string literal (cf. R"(...)"): backslashes are literal, so
# \d reaches the regex engine unharmed.
#   (?<!\w)   negative lookbehind (zero width): the character just LEFT of the
#             match must not be a word character (letter, digit, underscore),
#             so the number must not be glued to a name: the 15 in "x15" is
#             skipped, ": 15" or a number at the very start is found
#   \d+       one or more digits
# .search(s) returns the FIRST match anywhere in s (std::regex_search) as a
# match object, or None when there is no match.
_INT_TOKEN = re.compile(r"(?<!\w)\d+")


def _prefix_letters(prefix):
    """First position of a standalone A/B/C letter inside `prefix`.

    re.search() returns only the FIRST occurrence, as a match object whose
    .start() is its character offset; we keep that one per letter (the prompt
    precedes the result lines, so the earliest occurrence is the prompt
    itself).

    Parameters:
      prefix : the text before the first result (see _prompt_prefix)
    Returns:
      dict {"A": int, "B": int, "C": int} -- offset of the letter inside
      `prefix`, or -1 when the letter does not occur standalone.
    """
    # C++: std::map<std::string, int> pos;   {} is an empty dict literal.
    # -1 is the "not found" sentinel, like std::string::npos.
    pos = {}
    # ("A", "B", "C") is a tuple: an immutable list, written with parentheses.
    # The loop visits its three elements in order (range-for over a list).
    for letter in ("A", "B", "C"):
        # r"\b%s\b" % letter is printf-style formatting: %s is replaced by
        # the letter, giving the patterns \bA\b, \bB\b and \bC\b.
        #   \b   word boundary (zero width): the letter must stand alone --
        #        "A:", "(A)" and "vir A in" match, the A in "ABC" or the a
        #        in "Waarde" does not
        #   re.IGNORECASE   case-insensitive, like std::regex::icase (so the
        #        lowercase English article "a" would also count as "A")
        m = re.search(r"\b%s\b" % letter, prefix, re.IGNORECASE)
        # pos[letter] = value inserts or overwrites (operator[] of a map).
        pos[letter] = m.start() if m else -1
    return pos


def _prefix_segments(prefix):
    """Number of separate prompt-looking segments in `prefix`.

    Prompt wordings all end in ':' or '.' or '>' or a newline, so splitting
    on those yields one segment per prompt:
        "Voer 'n positiewe heelgetal in.\n..."  -> 3
        "Voer n waarde in: Voer n waarde in: ..." -> 3
        "Voeg n heelgetal in >> \n..."          -> 3
    Empty fragments (the pieces between ">>" and a newline, say) are dropped:
    `if s.strip()` is an ordinary if, not a comprehension.

    Parameters:
      prefix : the text before the first result (see _prompt_prefix)
    Returns:
      int -- number of non-blank segments
    """
    # re.split(pattern, s) cuts s at every match of the pattern and returns
    # the list of pieces BETWEEN the matches (empty pieces included).
    #   [:!?.>]+   one or more of the characters  :  !  ?  .  >
    #              (inside [...] every character is literal, also . and ?)
    #   |          alternation: either the left or the right alternative
    #   \n+        one or more newline characters
    # So every prompt terminator (": ", ".", ">>", end of line) is a cut.
    parts = re.split(r"[:!?.>]+|\n+", prefix)
    segs = 0
    for s in parts:                 # range-for over the list
        # s.strip() returns a copy without leading/trailing whitespace
        # (trim).  An empty string is falsy, so blank pieces are skipped.
        if s.strip():
            segs += 1               # ++segs
    return segs


def ts10(exe, args):
    """Three separate input prompts appear in order (R1b, 2 marks).

    Three prompts demonstrably occurred => three separate input cycles ran.
    Evidence in two tiers, both prompt-only (result values play no role):
      tier 1  the prompt prefix carries standalone A/B/C letters -> 2 if in
              order, 1 if present but out of order;
      tier 2  letters absent from the prompt wording -> count prompt
              segments instead; >= 3 segments => 2 (the wording carries no
              letters to reorder, and every prompt precedes the results);
      neither -> 0.

    Parameters:
      exe  : path of the built program
      args : parsed command line (only .timeout is used, via _run)
    Returns:
      dict -- the TS10 row
    """
    # V1 is the input "6 4 5".  vc.VECTORS is a dict of dicts (map<string,
    # map<string,int>>); vc.vector_stdin(v) renders a vector as "A B C\n".
    res = _run(exe, vc.vector_stdin(vc.VECTORS["V1"]), args)
    out = res["stdout"]            # dict lookup with [] (like map::at)
    prefix = _prompt_prefix(out)
    pos = _prefix_letters(prefix)
    # LIST COMPREHENSION: builds a list in one expression.  Read the element
    # expression FIRST, then the loop, then the optional filter:
    # C++: std::vector<std::string> found;
    #      for (auto& l : {"A", "B", "C"})
    #          if (pos[l] >= 0) found.push_back(l);
    found = [l for l in ("A", "B", "C") if pos[l] >= 0]
    if len(found) == 3:                        # len() = .size()
        # Chained comparison, as in mathematics:
        #     pos["A"] < pos["B"]  and  pos["B"] < pos["C"]
        # (C++ would compare a bool with an int -- not the same thing.)
        if pos["A"] < pos["B"] < pos["C"]:
            # vc.row(ts, sub_item, awarded, max_marks, status, detail, **extra)
            # builds the row dict.  positions=pos is a keyword argument; it
            # lands in **extra and becomes an extra field "positions" in the
            # row's JSON.
            return vc.row("TS10", "R1b", 2, 2, "pass",
                          "prompts for A, B, C in order", positions=pos)
        # present, but the printed order differs — sort by position to show it
        # sorted() returns a NEW list in ascending order and leaves its
        # argument alone (list.sort() would sort in place).  key= is a
        # projection: elements are compared by key(element).  A lambda is an
        # inline anonymous function:
        #     [](const std::string& l) { return pos[l]; }
        shown = sorted(found, key=lambda l: pos[l])   # lambda l = "function of l"
        # "sep".join(list) concatenates the elements with sep in between
        # (a method of the separator string, not of the list).
        return vc.row("TS10", "R1b", 1, 2, "partial",
                      "three prompts present but out of order: "
                      + " -> ".join(shown),
                      positions=pos, order=False)
    # tier 2: no letters in the prompt wording -> count the prompt segments
    # (reached whenever fewer than three letters were found, so also when one
    # or two of them are present)
    segs = _prefix_segments(prefix)
    if segs >= 3:
        return vc.row("TS10", "R1b", 2, 2, "pass",
                      "three input prompts detected (prompt wording carries "
                      "no A/B/C letters)", segments=segs, positions=pos)
    # Adjacent string literals are concatenated at compile time (as in C++),
    # so the % formatting applies to the whole message.  "x or y" evaluates
    # to x when x is truthy, otherwise to y: with no letter found the join
    # gives "" and "none" is printed instead.
    # The extra field `missing` must list the ABSENT letters: feedback_af
    # renders it as "ontbreek: ..." (missing), so storing the detected
    # letters here would tell the student the wrong ones are absent.
    absent = [l for l in ("A", "B", "C") if pos[l] < 0]   # not detected
    return vc.row("TS10", "R1b", 0, 2, "fail",
                  "too few input prompts (%d found before the results; "
                  "letters detected: %s)" % (segs, "/".join(found) or "none"),
                  positions=pos, missing=absent, segments=segs)


# ---------------------------------------------------------------------------
# TS11 — output responds to input (dynamic, anti-hardcode)
# ---------------------------------------------------------------------------
def ts11(exe, args):
    """Stdout differs between two different inputs (R1c, 3 marks).

    Evidence E06 / misconception M02: a program with hardcoded answers
    prints the same thing no matter what is typed.  Correctness of the
    values is R2–R5's business; here we only check that the OUTPUT IS A
    FUNCTION OF THE INPUT.

    3 = outputs differ and both runs finished;
    1 = outputs differ but one run faulted (the fault is charged at TS38);
    0 = identical output (hardcoded, or nothing printed at all).

    Parameters:
      exe  : path of the built program
      args : parsed command line (only .timeout is used, via _run)
    Returns:
      dict -- the TS11 row
    """
    # Two runs with different input vectors.
    r1 = _run(exe, vc.vector_stdin(vc.VECTORS["V1"]), args)   # 6, 4, 5
    r3 = _run(exe, vc.vector_stdin(vc.VECTORS["V3"]), args)   # 10, 3, 4
    # != on strings compares the CONTENT (unlike != on C strings, which
    # compares addresses).
    if r1["stdout"] != r3["stdout"]:
        # vc.clean_run(res) is True when the run neither timed out nor was
        # killed by a signal (a non-zero exit code still counts as clean).
        # `and` short-circuits like &&.
        if vc.clean_run(r1) and vc.clean_run(r3):
            return vc.row("TS11", "R1c", 3, 3, "pass",
                          "output tracks the input on both vectors")
        # differ, but at least one run faulted: partial credit only
        why = []                       # empty list = std::vector<std::string>
        # `not` is the C++ `!` (logical negation): the run did NOT finish cleanly.
        if not vc.clean_run(r1):
            why.append("V1 " + vc.fault(r1))     # append = push_back
        if not vc.clean_run(r3):
            why.append("V3 " + vc.fault(r3))
        return vc.row("TS11", "R1c", 1, 3, "partial",
                      "output differs across inputs but a run faulted: "
                      + "; ".join(why))
    # identical output on different inputs
    # Truthiness: an empty (or all-whitespace) string counts as False, so
    # this is:  if (r1["stdout"].strip() == "")
    if not r1["stdout"].strip():
        return vc.row("TS11", "R1c", 0, 3, "fail",
                      "no output on either vector")
    return vc.row("TS11", "R1c", 0, 3, "fail",
                  "identical output on different inputs (hardcoded)")


# ---------------------------------------------------------------------------
# TS12/TS13 — static: eax captured after each input call (E07/E08)
# ---------------------------------------------------------------------------
def _captures(args):
    """Static capture report for prog.asm (see vpl_common.input_capture_report).

    Returns [] when prog.asm cannot be read — the rows then score 0 (TS12
    reports "0/0 input call(s) capture eax") instead of raising.

    Parameters:
      args : parsed command line; args.submission is the directory that holds
             prog.asm (default: the current working directory)
    Returns:
      list of dicts, one per input call (InputInt or InputUInt) in source
      order, each
      {"call": str, "capture": bool, "widths": list of str}.  capture is True
      when eax is taken somewhere safe (mov/push/arith) before it is
             overwritten; widths holds
      the stored size of each such store: "32", "16" or "8".
    """
    # try/except is try/catch.  OSError is the exception thrown by open()
    # (Python: raise; C++: throw) when the file does not exist or cannot be
    # read.  Without the handler the exception would abort the whole script.
    try:
        src = vc.read_source(args.submission)     # whole file as one string
    except OSError:
        return []                                 # [] is an empty list
    return vc.input_capture_report(src)


def ts12(exe, args):
    """eax captured after EVERY input call (R1d, 2 marks — static analysis).

    Rubric criterion (06 section R1, item d): as long as eax is set after
    each InputInt, the student understood how to read input from the
    console.  No value is ever executed or compared.

    Scoring: 2 marks if there are at least 3 input calls AND every one of
    them captures eax; 1 mark if at least 2 calls capture (a program with
    only two calls but both correct still gets 1); else 0.

    Parameters:
      exe  : unused (the function signature is shared by all dynamic tests)
      args : parsed command line; args.submission locates prog.asm
    Returns:
      dict -- the TS12 row
    """
    rep = _captures(args)
    calls = len(rep)              # number of InputInt calls found
    # sum(1 for c in rep ...) counts how many dicts have capture == True
    # The expression in parentheses is a GENERATOR EXPRESSION: it produces
    # the values 1, 1, ... lazily, one per list element that passes the
    # filter, and sum() adds them.  C++ equivalent:
    #     n = std::count_if(rep.begin(), rep.end(),
    #                       [](const Report& c) { return c.capture; });
    n = sum(1 for c in rep if c["capture"])
    if calls >= 3 and n == calls:
        # Multiple assignment: the right-hand side is a tuple (2, "pass")
        # that is unpacked into the two names, like structured bindings.
        awarded, status = 2, "pass"
    elif n >= 2:                  # elif = else if
        awarded, status = 1, "partial"
    else:
        awarded, status = 0, "fail"
    # "%d/%d ..." % (n, calls) is printf-style formatting; the arguments are
    # passed as a tuple.
    return vc.row("TS12", "R1d", awarded, 2, status,
                  "%d/%d input call(s) capture eax" % (n, calls),
                  captures=n, calls=calls)


def ts13(exe, args):
    """Captures store the FULL 32-bit value (R1e, 1 mark — static analysis).

    mov [a], al / mov [a], ax keeps only part of the value read (the
    byte/word-storage misconception).  Awarded when at least one capture
    exists and every capture is 32-bit.  A MISSING capture is TS12's
    charge; a WRONG width is this one's — so the two never double-penalise.

    Parameters:
      exe  : unused (static test; the signature is shared by all tests)
      args : parsed command line; args.submission locates prog.asm
    Returns:
      dict -- the TS13 row
    """
    rep = _captures(args)
    # flatten the per-call width lists into one list:
    # [w for c in rep for w in c["widths"]]  ==  append every inner list
    # Two `for` clauses in one comprehension = two nested loops, read left
    # to right:
    # C++: std::vector<std::string> widths;
    #      for (const auto& c : rep)
    #          for (const auto& w : c.at("widths")) widths.push_back(w);
    widths = [w for c in rep for w in c["widths"]]
    # `widths` used as a condition is True when the list is NON-empty
    # (truthiness: an empty list is False).  all(...) is std::all_of; it
    # returns True for an empty sequence, hence the non-empty check first
    # (`and` short-circuits).
    if widths and all(w == "32" for w in widths):
        return vc.row("TS13", "R1e", 1, 1, "pass",
                      "all %d capture(s) are 32-bit" % len(widths),
                      widths=widths)
    if not widths:                # i.e. widths.empty()
        return vc.row("TS13", "R1e", 0, 1, "fail",
                      "no eax capture found after any input call",
                      widths=widths)
    # set(generator) keeps the distinct values only (std::set); sorted()
    # returns them as a NEW list in ascending order.
    bad = sorted(set(w for w in widths if w != "32"))   # set() = unique values
    return vc.row("TS13", "R1e", 0, 1, "fail",
                  "sub-32-bit capture(s): " + ", ".join(bad),
                  widths=widths)


# ---------------------------------------------------------------------------
# Shared verdict for the two-run equality defences (TS31/TS33)
# ---------------------------------------------------------------------------
def _equality_verdict(base, pert, probe):
    """Compare a baseline run with a perturbed run.

    Returns (status, detail, extra) where status is one of
      'pass' - both runs finished and printed the same non-empty output,
      'skip' - a run faulted, or there is nothing to compare (not evidenced),
      'fail' - the perturbation changed the output (real violation).
    `probe` is the human-readable input description kept in the row so the
    feedback can quote it (agreed: quoting probe inputs is formative).

    Parameters:
      base  : result dict of the run with the ordinary input (see _run)
      pert  : result dict of the run with the perturbed input
      probe : human-readable description of the perturbed input
    Returns:
      TUPLE of three values (status, detail, extra) -- a Python function
      returns several values by returning one tuple.  status: "pass" /
      "skip" / "fail"; detail: str for the row; extra: dict of additional
      fields for the row (may be empty).
    """
    # `not` binds tighter than `or`: read as (not clean(base)) or (not clean(pert)).
    if not vc.clean_run(base) or not vc.clean_run(pert):
        why = []
        if not vc.clean_run(base):
            why.append("basis: " + vc.fault(base))    # append = push_back
        if not vc.clean_run(pert):
            why.append("toets: " + vc.fault(pert))
        # A tuple literal: the COMMAS make the tuple, the parentheses only
        # group it (needed here because it spans lines).  The third element
        # is a dict literal {key: value, ...}.
        return ("skip", "not evidenced: " + "; ".join(why),
                {"skip_reason": "fault", "probe": probe})
    if not base["stdout"].strip() and not pert["stdout"].strip():
        return ("skip", "not evidenced: no output to compare",
                {"skip_reason": "empty", "probe": probe})
    if base["stdout"] == pert["stdout"]:
        return ("pass", "identical output under perturbation",
                {"probe": probe})
    return ("fail", "perturbation changed the output",
            {"probe": probe})


def ts31(exe, args):
    """Extra stdin data after the third value must not change output.

    Baseline "6 4 5" vs "6 4 5 999 888": InputInt reads exactly three
    numbers, so the trailing data has to be ignored (defends R1b).

    Parameters:
      exe  : path of the built program
      args : parsed command line (only .timeout is used, via _run)
    Returns:
      dict -- the TS31 row.  awarded = max = 0: a "defence" row carries no
      marks itself; status "fail" tells the harness to zero rubric item R1b.
    """
    v = vc.VECTORS["V1"]           # the inner dict {"A": 6, "B": 4, ...}
    # %d formatting (printf); the arguments are given as a tuple.
    probe = "A=%d, B=%d, C=%d (met bykomende getalle)" % (v["A"], v["B"], v["C"])
    # "\n" is the newline escape, as in C++.  Two runs: ordinary input and the
    # same input with two extra numbers appended.
    base = _run(exe, "%d %d %d\n" % (v["A"], v["B"], v["C"]), args)
    pert = _run(exe, "%d %d %d 999 888\n" % (v["A"], v["B"], v["C"]), args)
    # TUPLE UNPACKING: the three values of the returned tuple are bound to
    # three names at once (C++17: auto [status, detail, extra] = ...;).
    status, detail, extra = _equality_verdict(base, pert, probe)
    if status == "pass":
        # **extra in a CALL unpacks the dict as keyword arguments:
        # f(**{"probe": "x"}) is the same as f(probe="x").  vc.row() collects
        # them again in its own **extra parameter and adds them to the row.
        return vc.row("TS31", "R1b", 0, 0, "pass",
                      "trailing data ignored; identical output (defended)",
                      **extra)   # **extra = unpack dict into keyword args
    if status == "skip":
        return vc.row("TS31", "R1b", 0, 0, "skip", detail, **extra)
    # defense="R1b": the rubric item the harness zeroes when this row fails.
    return vc.row("TS31", "R1b", 0, 0, "fail",
                  "trailing data changed the output -> R1b = 0 applies",
                  defense="R1b", **extra)


def ts32(exe, args):
    """EOF without trailing newline (was: defends R1c) — now a FRAMEWORK FLAG.

    Discovery during AI Test Generation (validated against the cohort):
    IO.inc's inputint only parses a final token when it is newline-terminated.
    stdin "6 4 5" (no NL) is seen by every program as (6,4,0), so this test
    cannot discriminate student code — it exercises the library, not the
    submission.  No deduction is applied; the row records the finding.
    See 08.AI_test_generation.md, validation findings.

    Parameters:
      exe  : path of the built program
      args : parsed command line (only .timeout is used, via _run)
    Returns:
      dict -- the TS32 row (awarded = max = 0 either way).  status "pass"
      when the five values of V1 still came out; otherwise status "flag"
      (an observation for the human marker, no deduction).
    """
    v = vc.VECTORS["V1"]
    # NOTE: no "\n" at the end -- the input ends immediately after the 5.
    res = _run(exe, "%d %d %d" % (v["A"], v["B"], v["C"]), args)
    # vc.expected_list("V1") is the expected result list [15, 24, 4, 4, 5].
    # vc.match(stdout, expected) grades the evidence as "exact" / "present"
    # / "none"; vc.matched(...) is True for the first two.
    if vc.matched(vc.match(res["stdout"], vc.expected_list("V1"))):
        return vc.row("TS32", "R1c", 0, 0, "pass",
                      "parses final token without newline (defended)")
    # Conditional (ternary) expression: a if cond else b.
    # The message below consists of adjacent string literals: Python joins
    # them at compile time (as C++ does), so "% why" formats the whole text.
    why = ("run faulted" if not vc.clean_run(res) else "final token dropped")
    return vc.row("TS32", "R1c", 0, 0, "flag",
                  "framework limitation: IO.inc InputInt drops a token without "
                  "trailing newline (%s); input seen as (6,4,0) — equivalent to "
                  "a C=0 case, covered by TS22/V7. NO deduction applied." % why,
                  framework_limitation=True)


def ts33(exe, args):
    """Stdout must be identical whether input arrives on one line or three.

    Baseline: one line  "10 3 4\n"   vs   three lines "10\n3\n4\n".
    (The old implementation compared vector_stdin() with itself — the same
    string twice — so it could never fail; see 08 validation findings.)
    Defends R1d: reading must not depend on the line layout of stdin.

    Parameters:
      exe  : path of the built program
      args : parsed command line (only .timeout is used, via _run)
    Returns:
      dict -- the TS33 row (awarded = max = 0: a defence row; "fail" makes
      the harness zero rubric item R1d, "skip" deducts nothing)
    """
    # V3 is the input "10 3 4".
    v = vc.VECTORS["V3"]
    probe = "A=%d, B=%d, C=%d (een reël vs drie reëls)" % (v["A"], v["B"], v["C"])
    # Same three numbers, laid out differently on stdin.
    one_line = _run(exe, "%d %d %d\n" % (v["A"], v["B"], v["C"]), args)
    three_line = _run(exe, "%d\n%d\n%d\n" % (v["A"], v["B"], v["C"]), args)
    # Tuple unpacking of the (status, detail, extra) result.
    status, detail, extra = _equality_verdict(one_line, three_line, probe)
    if status == "pass":
        # **extra: the dict is unpacked into keyword arguments (see TS31).
        return vc.row("TS33", "R1d", 0, 0, "pass",
                      "line layout of stdin irrelevant (defended)", **extra)
    if status == "skip":
        return vc.row("TS33", "R1d", 0, 0, "skip", detail, **extra)
    return vc.row("TS33", "R1d", 0, 0, "fail",
                  "stdin line layout changes the output -> R1d = 0 applies",
                  defense="R1d", **extra)


# Registry of this family's tests.  A dict literal that maps the test id to a
# 3-tuple (test function, rubric sub-item, maximum marks).
#   * ts10 WITHOUT parentheses is the function object itself (a function
#     pointer); ts10(...) would CALL it.
#   * Python 3.7+ dicts keep insertion order, so the tests run in the order
#     written here: TS10, TS11, TS12, TS13, TS31, TS32, TS33.
# C++: std::vector<std::tuple<Row(*)(const char*, Args&), const char*, int>>
#      (or a map) initialised with {{"TS10", {ts10, "R1b", 2}}, ...}.
TESTS = {
    "TS10": (ts10, "R1b", 2), "TS11": (ts11, "R1c", 3),
    "TS12": (ts12, "R1d", 2), "TS13": (ts13, "R1e", 1),
    "TS31": (ts31, "R1b", 0), "TS32": (ts32, "R1c", 0),
    "TS33": (ts33, "R1d", 0),
}


def main():
    """Build the submission, run every test, print the rows.

    Parameters: none (the command line is read via vc.common_parser)
    Returns:
      int -- process exit status: 0 when the tests ran, 1 when the build
      failed (the rows are then still printed, as "not_run").
    """
    # vc.common_parser() builds an argparse command-line parser (cf. getopt)
    # with the positional argument `submission` and the options --support,
    # --ts and --timeout.  parse_args() reads sys.argv (argv in <vector>
    # form); on an unknown option argparse prints a usage text and exits.
    ap = vc.common_parser("R1 input handling (TS10-TS13, TS31-TS33)")
    args = ap.parse_args()
    # args is an object whose attributes are the options, e.g. the directory
    # args.submission (default "." = current directory) and args.timeout.

    # vc.build() runs nasm twice and ld.  It returns a dict
    # {"ok": bool, "stage": str|None, "log": str, "exe": str|None}; stage
    # names the step that failed ("nasm_prog", "nasm_io" or "ld").
    bi = vc.build(args.submission, args.support)
    if not bi["ok"]:
        # Comprehension over TESTS.items(): .items() yields the (key, value)
        # pairs of the dict, here (ts, (fn, sub_item, max)).  v[1] and v[2]
        # index the tuple, so each element becomes (ts, sub_item, max) --
        # the triple that vc.not_run_rows() needs to build one "not_run" row
        # per test with the reason given.
        # vc.emit() prints the JSON document to stdout (build_info=bi adds
        # the "build" section) and the human summary to stderr.
        vc.emit("ts_r1_input.py",
                vc.not_run_rows("ts_r1_input.py",
                                [(ts, v[1], v[2]) for ts, v in TESTS.items()],
                                "build failed at stage: %s" % bi["stage"]),
                build_info=bi)
        return 1

    # Run every test: comprehension over TESTS.values() (the 3-tuples).  Each
    # tuple is unpacked into fn, _, _; "_" is an ordinary name used by
    # convention for a value that is deliberately ignored.
    # C++: for (auto& [fn, sub, mx] : tests) rows.push_back(fn(exe, args));
    rows = [fn(bi["exe"], args) for fn, _, _ in TESTS.values()]
    # vc.filter_rows(rows, args.ts) keeps only the rows whose id is in the
    # --ts option (e.g. "--ts TS10,TS12"); with no --ts it returns all rows.
    rows = vc.filter_rows(rows, args.ts)
    vc.emit("ts_r1_input.py", rows, build_info=bi)
    return 0


# Entry point.  __name__ is "__main__" only when this file is run as a
# script (not when it is imported by another module), so this is "call main()
# only if this is the program being run".  sys.exit(n) ends the process with
# exit status n (std::exit(n)).
if __name__ == "__main__":
    sys.exit(main())
