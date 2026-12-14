#!/usr/bin/env python3
# "Shebang": only used when this file is executed DIRECTLY (./ts_r5_average.py),
# where Linux looks the interpreter up in $PATH.  It must stay on line 1, so no
# comment may be written above it; the suite runs it with `python3 file.py`.
"""R5 average tests: TS23, TS24 (functional) + TS25 (metamorphic divisor check).

Rubric R5 total = 20 marks.

Key misconception targeted: Gemiddeld computed as sum/C instead of floor(sum/3)
(M11, M34). TS25 discriminates the two formulas directly.

TS25 probe design (validated on the cohort):
  probe 1 (10,3,4): correct gem=5, sum/C-gem=4, and no other printed result
      equals 4  -> '5 present' vs '4 present' cleanly separates the formulas.
  probe 2 (10,3,7): correct gem=6, sum/C-gem=2 (and deel=4, mod=2) -> '6
      present' is decisive for the correct formula.
"""

# C++: `import sys` loads sys (sys.argv, sys.exit); `import vpl_common as vc`
# is a NAMESPACE ALIAS — `namespace vc = vpl_common;` — so the shared helpers
# are called as vc.run_program(...), vc.row(...) and vc.VECTORS.
import sys

import vpl_common as vc


def _gem_match(exe, name, args, abc=None):
    """Run vector `name` (or custom abc); grade Gemiddeld, anchored.

    Returns (grade, res):
      * with abc=None the expected value comes from the vector table and
        grade is 'exact'/'present'/'none' for Gemiddeld ALONE (never the
        other results — cascade-bug fix);
      * with abc set (TS25 probe) grade is None and the caller computes
        its own probe expectation from the raw stdout.

    Parameters:
      exe:  path of the linked program (from vc.build()).
      name: vector id whose A/B/C feed the program when abc is None
            (ignored otherwise; TS25 passes "V3" but never uses it).
      args: parsed command line; args.timeout (seconds) caps the run.
      abc:  default parameter — DEFAULT VALUE None, i.e. when the caller
            omits it the run uses the vector's own A, B, C.  C++: same as
            `void f(..., std::optional<Triple> abc = std::nullopt)`;
            `abc is None` / `abc is not None` compare against nullptr.

    Returns:
      tuple(str_or_None, dict) — (grade, res): grade is the evidence grade
      for Gemiddeld, or None for a probe run; res is the raw run result
      (stdout/stderr/exit_code/signal/timed_out).
    """
    # Conditional expression (C++ ternary): the vector's stdin text when abc
    # is None, otherwise the custom triple formatted with printf-style
    # "%d %d %d\n" — abc is a TUPLE of three ints, so one %d per element.
    stdin = (vc.vector_stdin(vc.VECTORS[name]) if abc is None
             else "%d %d %d\n" % abc)
    res = vc.run_program(exe, stdin, timeout=args.timeout)
    if abc is not None:
        return None, res          # caller grades the probe itself
    # Anchored on the "gem" label only: the average is judged against its
    # own value, so a number printed for another result cannot rescue it.
    grade = vc.match_key(res["stdout"], "gem", vc.VECTORS[name]["gem"])
    return grade, res


def ts23(exe, args):
    """Documented example: Gem 5 (R5a, 5 marks).

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (per-run timeout in args.timeout).

    Returns:
      dict — one result row; extra key `faulted` is ["V1"] on a crash or
             timeout, [] on a clean run (drives the "crashed" wording).
    """
    m, res = _gem_match(exe, "V1", args)
    ok = vc.matched(m)             # 'exact' or 'present' = evidence
    faulted = [] if vc.clean_run(res) else ["V1"]   # ternary, see ts_r4
    # All-or-nothing: 5 marks when the value is evidenced, 0 otherwise.
    # The detail is `"..." % m` when ok (the % binds tighter than if/else).
    return vc.row("TS23", "R5a", 5 if ok else 0, 5,
                  "pass" if ok else "fail",
                  "V1 Gem 5 (%s)" % m if ok else "5 not evidenced",
                  faulted=faulted)


def ts24(exe, args):
    """Truncating vs exactly-divisible cases (R5b, 10 marks).

    Bands: 10 = all three averages right, 5 = at least one right,
    0 = none.

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (per-run timeout in args.timeout).

    Returns:
      dict — one result row; `observed` maps each vector to its evidence
             grade, `faulted` lists the vectors whose run crashed/hung.
    """
    cases = ["V3", "V6", "V5"]  # V3 truncates (17/3=5.67->5); others exact
    observed, faulted = {}, []     # empty dict (std::map) + empty list
    for n in cases:
        g, res = _gem_match(exe, n, args)
        observed[n] = g
        if not vc.clean_run(res):
            faulted.append(n)
    # List comprehension with a filter: the vectors whose stored grade
    # counts as evidence.
    correct = [n for n in cases if vc.matched(observed[n])]
    # Chained assignment per branch (C++: std::tie(awarded,status,detail)).
    if len(correct) == 3:
        awarded, status, detail = 10, "pass", "V3 (truncating), V6, V5 all correct"
    elif correct:
        awarded, status, detail = (5, "partial",
                                   "correct on %s only" % ", ".join(correct))
    else:
        awarded, status, detail = 0, "fail", "no average case correct"
    return vc.row("TS24", "R5b", awarded, 10, status, detail,
                  observed=observed, faulted=faulted)


def ts25(exe, args):
    """Divisor must be the constant 3, not C (R5c, 5 marks).

    probe 1 (10,3,4): gem=5 (correct) vs 4 (sum/C).
    probe 2 (10,3,7): gem=6 (correct) vs 2 (sum/C).
    Uses standalone-value presence, so it works on format-varied outputs.

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (per-run timeout in args.timeout).

    Returns:
      dict — one result row (max 5) with extra key `observed`: the list of
             the two probes with their input and what was present.
    """
    # A list of TUPLES (C++: std::vector<std::tuple<Triple,int,int>>).
    # Each probe is (input A,B,C | value the CORRECT formula prints |
    # value the sum/C formula would print):
    #   (10,3,4) sum=17 -> /3 = 5 correct,  /4 = 4 wrong
    #   (10,3,7) sum=20 -> /3 = 6 correct,  /7 = 2 wrong
    probes = [
        ((10, 3, 4), 5, 4),
        ((10, 3, 7), 6, 2),
    ]
    # Chained assignment: ONE value bound to two names (C++: a = b = 0).
    # div3 counts probes where the correct value shows up, divC the probes
    # that show ONLY the wrong value.
    div3 = divC = 0
    observed = []                   # std::vector<std::dict> for the report
    # The loop header unpacks each 3-tuple into three names per iteration
    # (structured bindings: auto [abc, correct, wrong] : probes).
    for abc, correct, wrong in probes:
        # Keyword argument: `abc=abc` sets the parameter by NAME, as C++17
        # allows for designated init; the "V3" position is then unused
        # (see _gem_match).
        _, res = _gem_match(exe, "V3", args, abc=abc)
        out = res["stdout"]   # probe runs are presence-based by design
        # present_values(out, [x]) is True when x occurs as a standalone
        # integer token (a wrong-value digit glued to a neighbour never
        # counts, see vc.present_values).
        has_correct = vc.present_values(out, [correct])
        # NB in probe 2 `wrong` = 2 = the Modulus result as well, so
        # has_wrong is true for any honest output; only has_correct decides.
        has_wrong = vc.present_values(out, [wrong])
        observed.append({"input": abc, "correct_present": has_correct,
                          "wrong_present": has_wrong})
        if has_correct:             # `+=` is the C++ compound assignment
            div3 += 1               # (div3 = div3 + 1)
        # `and` / `not` are C++ && / !; a probe that shows the wrong value
        # WITHOUT the right one is evidence for the sum/C formula.
        if has_wrong and not has_correct:
            divC += 1
    # Four mutually exclusive outcomes, checked in order (a plain
    # if/else-if chain); the first match returns, so the order matters:
    # both probes correct -> full marks, both probes showing the wrong
    # value -> 0 with the "sum/C" diagnosis, only one correct -> 0 (the
    # probe is inconclusive there), anything else -> no formula identified.
    if div3 == 2:
        return vc.row("TS25", "R5c", 5, 5, "pass",
                      "divisor demonstrably the constant 3 on both probes",
                      observed=observed)
    if divC == 2:
        return vc.row("TS25", "R5c", 0, 5, "fail",
                      "Gem tracks sum/C (not sum/3)", observed=observed)
    if div3 == 1:
        return vc.row("TS25", "R5c", 0, 5, "fail",
                      "divisor 3 confirmed on one probe only", observed=observed)
    return vc.row("TS25", "R5c", 0, 5, "fail",
                  "neither formula reproduced", observed=observed)


# The test table: TS id -> (function, rubric sub-item, maximum marks).
# C++: std::map<std::string, std::tuple<TestFn, std::string, int>>.
TESTS = {
    "TS23": (ts23, "R5a", 5),
    "TS24": (ts24, "R5b", 10),
    "TS25": (ts25, "R5c", 5),
}


def main():
    """Build the submission, run the three R5 tests, emit the JSON rows.

    Parameters: none (the command line comes from sys.argv).

    Returns:
      int — 1 when the build failed, 0 when all tests ran.
    """
    ap = vc.common_parser("R5 average (TS23-TS25)")
    args = ap.parse_args()          # argparse: reads sys.argv -> namespace

    bi = vc.build(args.submission, args.support)   # nasm x2 + ld
    if not bi["ok"]:
        # Build failed -> one "not_run" row per test.  This time the
        # comprehension does NOT unpack the tuple: it indexes it (v[1] is
        # the sub-item, v[2] the maximum) — the same thing as ts_r4's
        # `(ts, sub, mx)` unpacking, written differently.
        vc.emit("ts_r5_average.py",
                vc.not_run_rows("ts_r5_average.py",
                                [(ts, v[1], v[2]) for ts, v in TESTS.items()],
                                "build failed at stage: %s" % bi["stage"]),
                build_info=bi)
        return 1
    # List comprehension (C++: std::transform over TESTS.values()): every
    # test of this family returns ONE row dict, so the list of rows is
    # built in one expression — no extend() needed (unlike ts_r4, whose
    # TS36 returns two rows).
    rows = [fn(bi["exe"], args) for fn, _, _ in TESTS.values()]
    rows = vc.filter_rows(rows, args.ts)   # honour --ts, else keep all
    vc.emit("ts_r5_average.py", rows, build_info=bi)
    return 0                          # 0 = success exit status


if __name__ == "__main__":
    # Run only when this file is the program started (not when imported);
    # sys.exit(status) sets the process exit code (0 = ok, 1 = failure).
    sys.exit(main())
