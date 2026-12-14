#!/usr/bin/env python3
# "Shebang": only used when this file is EXECUTED directly (./ts_r4_divmod.py)
# — Linux looks the interpreter up in $PATH.  It must stay on line 1, so no
# comment may be written above it.  The suite runs it with `python3 file.py`
# instead (vc.run_family uses sys.executable), where the shebang is ignored.
"""R4 division & modulus tests: TS19–TS22 (functional) + TS36 (metamorphic).

Rubric R4 automated = 12 marks (the remaining 3 marks are human: H4a/H4b,
fed by the deferred T4 instrumentation).

Metamorphic oracle (TS36): Deel * C + Mod == Produk — needs strict numeric
parse, so runs without a parseable pair are skipped there (faults are
TS22/TS38's business; missing values are TS19–TS21's).
"""

# C++: `import sys` loads the sys module (sys.argv, sys.stdout, sys.exit) —
# nothing enters this file's namespace, so sys.exit is written in full.
# `import vpl_common as vc` is a NAMESPACE ALIAS (like `namespace vc =
# vpl_common;`): our shared helpers are called as vc.run_program(...),
# vc.row(...), and vc.VECTORS is the shared input-vector catalogue.
import sys

import vpl_common as vc


def _match(exe, name, args, keys):
    """Run vector `name`; grade the given KEYS with the anchored matcher.

    Returns (grade, res).  Each key is judged through its OWN label
    (vc.match_keys -> vc.match_key), so e.g. Deel is never credited by a
    number that belongs to Modulus (phantom-pass fix, D4).

    Parameters:
      exe:  path of the linked program (from vc.build()).
      name: vector id, e.g. "V3" — looked up in vc.VECTORS.
      args: parsed command line; args.timeout (seconds) caps this run.
      keys: list of result keys to grade, e.g. ["deel"] or ["mod"].

    Returns:
      tuple(str, dict) — (grade, res) where grade is one of 'exact',
      'present' or 'none' (see vc.match_keys), and res is the raw run
      result dict (stdout/stderr/exit_code/signal/timed_out).
    """
    res = vc.run_program(exe, vc.vector_stdin(vc.VECTORS[name]),
                         timeout=args.timeout)
    # Dict comprehension: `{k: value for k in keys}` builds the whole map
    # in one expression (C++: loop that does expects[k] = ...), giving e.g.
    # {"deel": 4, "mod": 4} — the expected values for this vector.
    expects = {k: vc.VECTORS[name][k] for k in keys}   # dict comprehension
    return vc.match_keys(res["stdout"], expects), res   # tuple return


def _strict_pair(exe, name, args):
    """Strictly parsed (deel, mod) or (None, None).

    "Strict" = the run must be clean (no crash, no timeout) and the output
    must parse to the five documented values; anything else gives
    (None, None) so the metamorphic check TS36 can skip that vector
    instead of comparing garbage.

    Parameters:
      exe:  path of the linked program.
      name: vector id, looked up in vc.VECTORS.
      args: parsed command line; args.timeout caps this run.

    Returns:
      tuple(int, int) — (deel, mod) for the vector, or (None, None)
      (C++: std::pair<int,int> holding two nullptr-like sentinels).
    """
    res = vc.run_program(exe, vc.vector_stdin(vc.VECTORS[name]),
                         timeout=args.timeout)
    if not vc.clean_run(res):
        return None, None
    vals, _ = vc.parse_results(res["stdout"])
    if vals is None:            # parse failed: no five numbers to trust
        return None, None
    # vc.KEYS order is [som, produk, deel, mod, gem], so element 2 is the
    # quotient and element 3 the remainder (C++: vals[2]).
    return vals[2], vals[3]


def ts19(exe, args):
    """Documented example: Deel 4, Mod 4 (R4a, 3 marks).

    Both values are required, each anchored to its own label — a program
    that prints Deel 4 but a garbage Modulus scores 0 here (honestly:
    R4a covers the documented pair), while the garbage itself is charged
    under R4c/R4d.

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (args.timeout used by the V1 run).

    Returns:
      dict — one result row; extra key `faulted` lists the vectors on which
             this run faulted ([] when clean), so the feedback can say
             "crashed" rather than "wrong value".
    """
    m, res = _match(exe, "V1", args, ["deel", "mod"])
    ok = vc.matched(m)         # 'exact' or 'present' counts as evidence
    # `[] if clean else ["V1"]` = ternary: an empty fault list for a clean
    # run, otherwise the one vector that was tried.
    faulted = [] if vc.clean_run(res) else ["V1"]
    # Two ternaries again: `3 if ok else 0` is the all-or-nothing mark
    # (the `% m` formats FIRST, because % binds tighter than if/else, so
    # the detail line is "…(%s)" % m when ok, "(4,4) not evidenced" else).
    return vc.row("TS19", "R4a", 3 if ok else 0, 3,
                  "pass" if ok else "fail",
                  "V1 Deel 4, Mod 4 (%s)" % m if ok else "(4,4) not evidenced",
                  faulted=faulted)


def ts20(exe, args):
    """Truncating division cases V3, V4, V6 (R4b, 4 marks).

    Scored in bands: 4 = all three quotients right, 2 = at least one right,
    0 = none (V1 alone is not enough — it is the documented example).

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (per-run timeout in args.timeout).

    Returns:
      dict — one result row; `observed` maps each vector to its evidence
             grade, `faulted` lists the vectors whose run crashed/hung.
    """
    cases = ["V3", "V4", "V6"]
    # Tuple unpacking binds two names in one statement to two literals:
    # observed starts as an EMPTY dict (C++: std::map<std::string,std::string>
    # that gets filled below) and faulted as an empty vector.
    observed, faulted = {}, []
    for n in cases:
        # `g, res = ...` unpacks the (grade, result) pair _match returns.
        g, res = _match(exe, n, args, ["deel"])
        observed[n] = g                    # grade of this vector, by key
        if not vc.clean_run(res):          # crashed or timed out
            faulted.append(n)              # so the feedback may say "crashed"
    # List comprehension with a filter: keep the vector ids whose stored
    # grade counts as evidence ('exact' or 'present').
    correct = [n for n in cases if vc.matched(observed[n])]
    # A chained assignment (C++: std::tie(awarded, status, detail) = ...):
    # all three names are bound in one go in each branch of the if/elif.
    if len(correct) == 3:
        awarded, status, detail = 4, "pass", "V3, V4, V6 quotients all correct"
    elif correct:                          # 1 or 2 of the three correct
        awarded, status, detail = (2, "partial",
                                  "correct on %s only" % ", ".join(correct))
    else:
        awarded, status, detail = 0, "fail", "only V1-level division works"
    # `status` and `detail` are passed positionally as the 5th and 6th
    # arguments of vc.row(); the two after them are extra row keys.
    return vc.row("TS20", "R4b", awarded, 4, status, detail,
                  observed=observed, faulted=faulted)


def ts21(exe, args):
    """Modulus cases V2, V3, V5, V6 (R4c, 3 marks).

    Scored in bands: 3 = all four remainders right, 1.5 = at least one
    right (a deliberate half-mark: partial credit), 0 = none.

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (per-run timeout in args.timeout).

    Returns:
      dict — one result row; `observed` maps each vector to its evidence
             grade, `faulted` lists the vectors whose run crashed/hung.
    """
    cases = ["V2", "V3", "V5", "V6"]
    observed, faulted = {}, []       # see ts20: empty dict + empty list
    for n in cases:
        g, res = _match(exe, n, args, ["mod"])
        observed[n] = g
        if not vc.clean_run(res):
            faulted.append(n)
    correct = [n for n in cases if vc.matched(observed[n])]
    # Chained assignment per branch (see ts20); the partial band awards the
    # float 1.5 — Python numbers are doubles here, no integer division.
    if len(correct) == 4:
        awarded, status, detail = 3, "pass", "all four modulus cases correct"
    elif correct:
        awarded, status, detail = (1.5, "partial",
                                   "correct on %s only" % ", ".join(correct))
    else:
        awarded, status, detail = 0, "fail", "no modulus case correct"
    return vc.row("TS21", "R4c", awarded, 3, status, detail,
                  observed=observed, faulted=faulted)


def ts22(exe, args):
    """Degenerate input + 32-bit scale (R4d, 2 marks).

    V7 POLICY: C=0 input is NOT scored (input validation not taught; see
    07 note 6) — its outcome is reported as a flag by ts_liveness.py.
    R4d is therefore scored on V8 alone: exact 32-bit round trip.

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (per-run timeout in args.timeout).

    Returns:
      dict — one result row; extras `v8_match` (the evidence grade of V8),
             `v7_scored` (always False: records the C=0 policy for the
             feedback) and `faulted`.
    """
    # V8 = the 32-bit stress vector: A=46340, B=46341 gives
    # Produk = 2147441940, just below 2^31, so every one of the five
    # results exercises the high half of a 32-bit register.
    m8, res = _match(exe, "V8", args, ["som", "produk", "deel", "mod", "gem"])
    # A dict literal indexed by the grade IS the C++ switch statement:
    # {"exact": 2, ...}[m8] looks m8 up and yields its mark (2 / 1 / 0).
    awarded = {"exact": 2, "present": 1, "none": 0}[m8]
    faulted = [] if vc.clean_run(res) else ["V8"]
    # Nested ternary: awarded == 2 -> pass, any credit (1) -> partial,
    # 0 -> fail.  `awarded` is used as a truth value (0 is false) again.
    return vc.row("TS22", "R4d", awarded, 2,
                  "pass" if awarded == 2 else ("partial" if awarded else "fail"),
                  "V8 32-bit round trip (%s)" % m8,
                  v8_match=m8, v7_scored=False, faulted=faulted)


def ts36(exe, args):
    """Metamorphic cross-check: Deel * C + Mod == Produk (defends R4b/R4c).

    V7 excluded (V7 policy: 07 note 6) — never deducts on degenerate input.

    This is a DEFENCE test: its rows carry max = 0 (they earn nothing
    themselves) and their `sub_item` names the item they defend — when the
    row fails, vpl_report.py zeroes that whole rubric item (R4b or R4c).

    Parameters:
      exe:  path of the linked program.
      args: parsed command line (per-run timeout in args.timeout).

    Returns:
      list[dict] — two rows (one defending R4b, one defending R4c), each
                   with max = 0 and extras `defense`, `mismatches` (the
                   vectors that broke the relation) and `checked`.
    """
    # Tuple unpacking of three literals: two empty lists (the vectors on
    # which the quotient / the remainder looks wrong) and a counter of the
    # runs that could actually be checked.
    bad_b, bad_c, checked = [], [], 0
    # `for name in vc.VECTORS` iterates a dict: name takes each KEY in
    # insertion order (V1..V8), i.e. each vector id.
    for name in vc.VECTORS:
        if name == "V7":
            continue          # `continue` = goto past this iteration
        v = vc.VECTORS[name]  # the dict of expected values for this vector
        d, m = _strict_pair(exe, name, args)
        if d is None:
            continue  # fault/unparseable: penalised elsewhere, not here
        checked += 1
        # The metamorphic relation itself.  Python integers are ARBITRARY
        # PRECISION (they never overflow, unlike int/long in C++), so
        # d * C + m is computed exactly even when it exceeds 32 bits —
        # the comparison is therefore trustworthy for V8 as well.
        if d * v["C"] + m != v["produk"]:
            # relation broken: identify which side deviates from spec
            if d != v["deel"]:
                bad_b.append(name)   # the quotient is off the spec value
            if m != v["mod"]:
                bad_c.append(name)   # the remainder is off the spec value
            if d == v["deel"] and m == v["mod"]:
                # Cannot happen for these vectors: a correct pair always
                # satisfies the relation (deel*C + mod == produk by
                # construction).  Kept as a defensive fallback that blames
                # the quotient side rather than dropping the break silently.
                bad_b.append(name)  # produk side impossible; credit defensively
    # A list literal built from two vc.row() calls: one defence row per
    # defended item.  Each row's status is "fail" when its list of
    # mismatches is non-empty (a non-empty list is truthy), else "pass".
    rows = [
        vc.row("TS36", "R4b", 0, 0,
               "fail" if bad_b else "pass",
               ("quotient breaks relation on: " + ", ".join(bad_b)
                if bad_b else
                "quotient never the cause of a relation break "
                "(%d run(s) checked)" % checked),
               defense="R4b", mismatches=bad_b, checked=checked),
        vc.row("TS36", "R4c", 0, 0,
               "fail" if bad_c else "pass",
               ("remainder breaks relation on: " + ", ".join(bad_c)
                if bad_c else
                "remainder never the cause of a relation break "
                "(%d run(s) checked)" % checked),
               defense="R4c", mismatches=bad_c, checked=checked),
    ]
    return rows


# The test table: TS id -> (function, rubric sub-item, maximum marks).
# C++: std::map<std::string, std::tuple<TestFn, std::string, int>>.
# TS36 (max = 0) is the defence test: no marks, it only can zero R4b/R4c.
TESTS = {
    "TS19": (ts19, "R4a", 3),
    "TS20": (ts20, "R4b", 4),
    "TS21": (ts21, "R4c", 3),
    "TS22": (ts22, "R4d", 2),
    "TS36": (ts36, "R4b/R4c", 0),
}


def main():
    """Build the submission, run every R4 test, emit the JSON result rows.

    Parameters: none (the command line comes from sys.argv).

    Returns:
      int — 1 when the build failed, 0 when all tests ran.
    """
    # argparse setup (see vc.common_parser): positional `submission` plus
    # --support / --ts / --timeout; parse_args() returns the values in a
    # namespace object (args.submission, args.timeout, ...).
    ap = vc.common_parser("R4 division & modulus (TS19-TS22, TS36)")
    args = ap.parse_args()

    # nasm + ld; `bi["ok"]` is a dict key lookup (C++: bi.at("ok")).
    bi = vc.build(args.submission, args.support)
    if not bi["ok"]:
        # Build failed -> one "not_run" row per MARKED test: the
        # comprehension unpacks each dict value into (fn, sub, mx) and the
        # `if` drops TS36, so no TS36 row at all is emitted here (its rows
        # carry no marks and cannot mean anything without a run).
        vc.emit("ts_r4_divmod.py",
                vc.not_run_rows("ts_r4_divmod.py",
                                [(ts, sub, mx) for ts, (fn, sub, mx)
                                 in TESTS.items() if ts != "TS36"],
                                "build failed at stage: %s" % bi["stage"]),
                build_info=bi)
        return 1

    rows = []                          # every row this family will report
    for fn, _, _ in TESTS.values():    # unpack the tuple, ignore fields 2-3
        r = fn(bi["exe"], args)        # one dict (a normal test) or a list (TS36)
        # list.extend adds ALL elements (C++ vector::insert); a single dict
        # is wrapped into a one-element list first.  isinstance(x, list)
        # tests the run-time type of the returned object.
        rows.extend(r if isinstance(r, list) else [r])
    # Honour `--ts TS20`: keep only the requested ids (no-op without --ts).
    rows = vc.filter_rows(rows, args.ts)
    # emit(): JSON document to stdout, human-readable summary to stderr.
    vc.emit("ts_r4_divmod.py", rows, build_info=bi)
    return 0                          # 0 = success exit status


if __name__ == "__main__":
    # `__name__` is "__main__" only when this file is the program started,
    # not when it is imported; sys.exit(status) sets the process exit code
    # (0 = ok, 1 = failure), so main()'s return value is passed on.
    sys.exit(main())
