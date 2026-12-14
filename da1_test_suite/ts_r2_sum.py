#!/usr/bin/env python3
# The line above is the "shebang": on Linux it tells the kernel which
# interpreter to start when the file is executed directly (python3 here).
# It is not Python code and plays no role when the file is imported.
# The string literal below is the module "docstring": a string written as
# the very first statement of a module or function is kept as documentation
# (like a Doxygen comment) and has no effect on what the program does.

"""R2 sum tests: TS14, TS15 (functional), TS18 (consistency), TS34 (defence).

Rubric R2 total = 10 marks (R2c here) — TS18 also carries R3c (1 mark),
produced in this script so the cross-cutting check runs only once.

Evidence: stdout graded even on faulted runs; the label-anchored matcher
(vc.match_key) grades Som ALONE, so errors in other formulas (R3–R5) can
never leak into R2. Faults are TS22/TS38's business; a faulted defence run
(TS34) is reported as 'skip' and deducts nothing.
"""

# C++: like #include <sys>.  A module's contents are reached with a dot, so
# `sys.exit` further down is used like `sys::exit`.
import sys

# `import x as y` binds the module to a shorter alias:
# C++: namespace vc = vpl_common;
# vpl_common.py holds the shared helpers; below they all appear as vc.<name>.
# Python searches the directory of the script being run, so the import works
# from any working directory.
import vpl_common as vc


# `def` defines a function.  There are no parameter or return types: a
# parameter is just a name bound to whatever object the caller passes
# (dynamic typing, like `auto` that may change type).  There are no braces
# either: the colon ends the signature, and every following line that is
# indented one level deeper (4 spaces) belongs to the function.  A leading
# underscore in the name is only a convention for "internal helper".
def _som_match(exe, name, args):
    """Run vector `name`; grade Som with the LABEL-ANCHORED matcher (D4).

    Parameters:
      exe:  path of the built student program
      name: vector id ("V1", ...), a key of vc.VECTORS
      args: parsed command line; only args.timeout is used here

    Returns (grade, res): grade is 'exact'/'present'/'none' for the Som
    value only (never the other four results — that coupling was the old
    cascade bug), res is the raw run dict so callers can record faults.
    """
    # vc.VECTORS is a dict: an insertion-ordered map keyed by a string.
    # C++: std::map<std::string, Vector>, where Vector holds A, B, C and the
    # five expected results under the keys "A", "B", "C", "som", "produk",
    # "deel", "mod", "gem".  VECTORS[name] is the lookup VECTORS.at(name).
    # vc.vector_stdin(...) turns the vector into the input text for its A, B
    # and C ("6 4 5\n" for V1) that is piped to the program's stdin.
    # run_program() starts the built executable with that input and returns
    # a dict with the keys "stdout", "stderr", "exit_code", "signal",
    # "timed_out".  `timeout=args.timeout` is a KEYWORD argument: the value
    # is bound to the parameter by name instead of by position (no direct
    # C++ equivalent; compare designated initialisers).  args.timeout is the
    # --timeout command-line option in seconds.  A call may be spread over
    # several lines while it is inside parentheses; no line-join is needed.
    res = vc.run_program(exe, vc.vector_stdin(vc.VECTORS[name]),
                         timeout=args.timeout)
    # match_key(stdout, key, expected) grades ONE labelled result.  It is
    # anchored on the label that owns the value (four tiers, documented in
    # vpl_common.py), so a number printed for another label can never be
    # credited as Som.  res["stdout"] is a dict lookup: res.at("stdout").
    # The result is one of the strings "exact", "present" or "none".
    grade = vc.match_key(res["stdout"], "som", vc.VECTORS[name]["som"])
    # Returning several values: `return a, b` packs them into a tuple (a
    # fixed-size sequence that may mix types: std::tuple, or a tiny struct).
    return grade, res


def ts14(exe, args):
    """Documented example: Som = 15 (R2a, 4 marks).

    Parameters:
      exe:  path of the built student program
      args: parsed command line (args.timeout)

    Returns: one result row (a dict) for the report.
    """
    # Tuple unpacking: the helper returns the pair (grade, run dict) and the
    # two names receive its elements.
    # C++: auto [m, res] = _som_match(exe, "V1", args);
    m, res = _som_match(exe, "V1", args)
    # matched() is True for "exact" and for "present": either is evidence.
    ok = vc.matched(m)
    # Conditional expression, written `A if cond else B`.
    # C++: faulted = vc.clean_run(res) ? std::vector<std::string>{}
    #                                   : std::vector<std::string>{"V1"};
    # [] is an empty list (std::vector) and ["V1"] a list holding one string.
    # clean_run() is True when the program neither timed out nor was killed
    # by a signal; `faulted` therefore names the vectors whose run crashed.
    faulted = [] if vc.clean_run(res) else ["V1"]
    # row() builds the result-row dict (see vpl_common.row).  The first six
    # arguments are positional: ts, sub_item, awarded, max, status, detail.
    return vc.row("TS14", "R2a", 4 if ok else 0, 4,
                  "pass" if ok else "fail",
                  # `%` formats a string like printf; %s is replaced by the
                  # grade.  Precedence: % binds tighter than
                  # `... if ... else ...`, so this argument reads
                  #   ok ? "V1 Som 15 (" + m + ")" : "15 not evidenced"
                  "V1 Som 15 (%s)" % m if ok else "15 not evidenced",
                  # `faulted=faulted` is a keyword argument.  row() collects
                  # such extras in its `**extra` parameter (a dict filled
                  # with the keyword arguments) and copies them into the
                  # row, so the row gets an extra key "faulted".
                  # feedback_af.py uses it to say "the program crashed"
                  # instead of "wrong value".
                  faulted=faulted)


def ts15(exe, args):
    """Additional vectors V2, V3, V6 (R2b, 5 marks).

    Parameters:
      exe:  path of the built student program
      args: parsed command line (args.timeout)

    Returns: one result row (a dict) for the report.
    """
    # A list of strings.
    # C++: std::vector<std::string> cases{"V2", "V3", "V6"};
    cases = ["V2", "V3", "V6"]
    # Two assignments at once: the right-hand side ({}, []) is a tuple that
    # is unpacked into the two names.  {} is an empty dict, [] an empty list.
    #   observed  C++: std::map<std::string, std::string>  vector -> grade
    #   faulted   C++: std::vector<std::string>  vectors whose run crashed
    observed, faulted = {}, []
    # Range-based for loop:  C++: for (const auto& n : cases)
    for n in cases:
        g, res = _som_match(exe, n, args)
        observed[n] = g               # map[n] = value (insert or overwrite)
        # `not` is C++ `!`: record the vector when its run was not clean.
        if not vc.clean_run(res):
            faulted.append(n)         # append = push_back
    # C++: std::vector<std::string> correct;
    #      for (auto& n : cases)
    #          if (vc.matched(observed[n])) correct.push_back(n);
    # A "list comprehension" writes that whole loop as one expression: the
    # element expression (`n`) comes FIRST, then `for ... in ...`, then the
    # optional filter `if ...`.
    correct = [n for n in cases if vc.matched(observed[n])]
    # len(x) is x.size(): all three correct -> full marks.
    if len(correct) == 3:
        # Three values assigned at once: the right-hand side is a tuple.
        awarded, status, detail = 5, "pass", "V2, V3, V6 all correct"
    # `elif` means `else if`.  A non-empty list counts as true and an empty
    # one as false ("truthiness"), so this reads: else if anything is right.
    elif correct:
        # The parentheses only group the tuple.  ", ".join(list) glues the
        # list elements together with ", " between them, and %s inserts it.
        awarded, status, detail = (2.5, "partial",
                                   "correct on %s only" % ", ".join(correct))
    else:
        awarded, status, detail = 0, "fail", "no additional vector correct"
    # observed and faulted become extra keys of the row (keyword arguments
    # collected by row()'s **extra); feedback_af.py reads both.
    return vc.row("TS15", "R2b", awarded, 5, status, detail,
                  observed=observed, faulted=faulted)


def ts18(exe, args):
    """Compute-vs-print consistency across ALL vectors (R2c + R3c, 1+1 marks).

    A register clobber between computation and printing shows up as a wrong
    printed Som/Produk on some vector while other results are right.
    Faulted runs are skipped (penalised by TS22/TS38), and V7 is excluded
    entirely (V7 policy: 07 note 6).

    Parameters:
      exe:  path of the built student program
      args: parsed command line (args.timeout)

    Returns: a LIST of two row dicts: [row for R2c, row for R3c].
    """
    # bad_som / bad_produk (each a std::vector<std::string>) collect the
    # vectors whose PRINTED Som / Produk disagrees with the expected value.
    bad_som, bad_produk = [], []
    # Iterating over a dict visits its KEYS, in insertion order (V1 .. V8).
    # C++: for (const auto& [name, vec] : VECTORS) — but only name is taken.
    for name in vc.VECTORS:
        if name == "V7":
            continue                # skip to the next iteration (as in C++)
        res = vc.run_program(exe, vc.vector_stdin(vc.VECTORS[name]),
                             timeout=args.timeout)
        # A crashed or timed-out run says nothing about consistency: skip it
        # (the fault itself is charged by TS22/TS38 in other scripts).
        if not vc.clean_run(res):
            continue
        # match_key() is evaluated first and its grade goes to matched();
        # the vector is recorded when the answer is "none".
        if not vc.matched(vc.match_key(res["stdout"], "som",
                                       vc.VECTORS[name]["som"])):
            bad_som.append(name)
        if not vc.matched(vc.match_key(res["stdout"], "produk",
                                       vc.VECTORS[name]["produk"])):
            bad_produk.append(name)
    # `0 if bad_som else 1`: a non-empty list is true, so one bad vector
    # costs the mark.  Precedence note for the detail argument: `+` binds
    # tighter than `... if ... else ...`, so it reads
    #   bad_som ? "printed Som wrong on: " + join(bad_som)
    #           : "printed Som consistent with spec ..."
    r2c = vc.row("TS18", "R2c", 0 if bad_som else 1, 1,
                 "fail" if bad_som else "pass",
                 "printed Som wrong on: " + ", ".join(bad_som) if bad_som
                 else "printed Som consistent with spec on all completed runs",
                 mismatches=bad_som)
    r3c = vc.row("TS18", "R3c", 0 if bad_produk else 1, 1,
                 "fail" if bad_produk else "pass",
                 "printed Produk wrong on: " + ", ".join(bad_produk)
                 if bad_produk else
                 "printed Produk consistent with spec on all completed runs",
                 mismatches=bad_produk)
    # One test, two rows: unlike the other tests this function returns a
    # list; main() below accepts both shapes.
    return [r2c, r3c]


def ts34(exe, args):
    """Permutation invariance of Som (defends R2b).

    Both runs must FINISH for the defence to be judged:
      * crash/timeout on either run -> 'skip' (not evidenced).  The crash
        is already charged by TS38 and a crash does not prove that Som
        depends on the order — no false accusation;
      * both finished -> Som must be 15 on (6,4,5) AND on (5,6,4).

    Parameters:
      exe:  path of the built student program
      args: parsed command line (args.timeout)

    Returns: one defence row (a dict, max = 0) with status "pass", "fail"
    or "skip".
    """
    # v1 now refers to the SAME dict object as VECTORS["V1"]; no copy is
    # made, because assignment binds a name to an object (like a reference).
    v1 = vc.VECTORS["V1"]
    # Human-readable description of the probe input.  It is stored in the row
    # as the extra key "probe" and quoted in the student feedback
    # ("volgorde-wissel" is Afrikaans for "order swapped").
    probe = "A=5, B=6, C=4 (volgorde-wissel)"
    # Run 1: the documented example (A=6, B=4, C=5).
    base = vc.run_program(exe, vc.vector_stdin(v1), timeout=args.timeout)
    # Run 2: the same three numbers in a different order -- "5 6 4" instead
    # of "6 4 5" (a rotation, not a swap of B and C).  This input is not in
    # the vector table, so the input text is written out literally
    # ("\n" is the newline that follows the third number).
    perm = vc.run_program(exe, "5 6 4\n", timeout=args.timeout)
    # `or` is the short-circuiting C++ ||.
    if not vc.clean_run(base) or not vc.clean_run(perm):
        why = []                    # one reason per run that did not finish
        # fault() returns a short reason such as "timeout" or
        # "killed by signal 8".  "basis" and "toets" are Afrikaans for the
        # base run and the test run.  `+` on strings concatenates them.
        if not vc.clean_run(base):
            why.append("basis: " + vc.fault(base))
        if not vc.clean_run(perm):
            why.append("toets: " + vc.fault(perm))
        # A defence row carries max = 0 and never adds marks.  vpl_report.py
        # reacts only to status "fail"; a "skip" is shown to the student as
        # an informational note ("not evidenced") and deducts nothing.
        return vc.row("TS34", "R2b", 0, 0, "skip",
                      "not evidenced: " + "; ".join(why),
                      skip_reason="fault", probe=probe)
    # Both runs finished: Som must be 15 in both orders, because a sum does
    # not depend on the order of its operands.
    m1 = vc.match_key(base["stdout"], "som", 15)
    m2 = vc.match_key(perm["stdout"], "som", 15)
    # `and` is the short-circuiting C++ &&.
    if vc.matched(m1) and vc.matched(m2):
        # Two string literals written one after the other are glued into one
        # string at compile time (C++ does the same with adjacent literals).
        return vc.row("TS34", "R2b", 0, 0, "pass",
                      "Som order-independent: 15 on (6,4,5) and (5,6,4) "
                      "(defended)", probe=probe)
    # The defence FAILED.  vpl_report.py then sets the rubric item named by
    # the row's sub_item (R2b) to 0 marks.  The extra keys only keep the
    # evidence in the JSON: "defense" repeats the item name, "v1" and
    # "permuted" hold the two grades.
    return vc.row("TS34", "R2b", 0, 0, "fail",
                  "Som not order-independent -> R2b = 0 applies",
                  defense="R2b", v1=m1, permuted=m2, probe=probe)


# A module-level dict; the upper-case name is the convention for a constant.
# It maps the test id to a 3-tuple (function, rubric sub-item, max marks).
# C++: std::map<std::string,
#               std::tuple<Row (*)(std::string, Args), std::string, int>>
# The first element is the function OBJECT itself: `ts14` without
# parentheses does not call the function, it is a function pointer.  main()
# walks this table, so the tests run in the order written here.
# The sub-item and max columns are used ONLY when the build fails, to write
# one "not_run" row per test; in a normal run every test function names the
# sub-item and maximum in its own rows (TS18 writes two rows, hence its
# combined entry).  TS34 has max 0: it is a defence row.
TESTS = {
    "TS14": (ts14, "R2a", 4),
    "TS15": (ts15, "R2b", 5),
    "TS18": (ts18, "R2c/R3c", 2),
    "TS34": (ts34, "R2b", 0),
}


def main():
    """Build the submission, run every test of this family, print the rows.

    Parameters: none (the command line is read by argparse from sys.argv).

    Returns: the process exit status — 1 when the build failed, else 0.
    """
    # common_parser() returns an argparse command-line parser that already
    # knows the options shared by all family scripts: the submission
    # directory (a positional argument), --support, --ts and --timeout.
    ap = vc.common_parser("R2 sum (TS14, TS15, TS18, TS34)")
    # parse_args() reads the command line (sys.argv, like argv in main()) and
    # returns an object whose attributes hold the option values; an unknown
    # option makes it print a usage message and stop the program.
    # `args.timeout` below is therefore used like a struct member.
    args = ap.parse_args()

    # build() runs nasm twice and ld, and returns a dict with the keys "ok",
    # "stage" (the step that failed), "log" and "exe" (the built program).
    bi = vc.build(args.submission, args.support)
    # `not x` is C++ `!x`.
    if not bi["ok"]:
        # not_run_rows() makes one row with status "not_run" for every test,
        # so that the report still lists them all.  Its second argument is a
        # list comprehension over TESTS.items(), which yields (key, value)
        # pairs.  C++ equivalent:
        #   std::vector<std::tuple<std::string, std::string, int>> spec;
        #   for (auto& [ts, v] : TESTS)      // unpack each pair
        #       spec.push_back({ts, std::get<1>(v), std::get<2>(v)});
        # v[1] and v[2] index the tuple (0-based).
        # emit() prints the JSON document to stdout and a summary to stderr.
        vc.emit("ts_r2_sum.py",
                vc.not_run_rows("ts_r2_sum.py",
                                [(ts, v[1], v[2]) for ts, v in TESTS.items()],
                                "build failed at stage: %s" % bi["stage"]),
                build_info=bi)
        return 1                # non-zero exit status: nothing was marked

    # rows accumulates the row dicts of all tests.
    # C++: std::vector<Row> rows;
    rows = []
    # .values() iterates over the dict's values (the 3-tuples).  Each tuple
    # is unpacked into three names; `_` is the customary name for a value
    # that is deliberately ignored (C++: std::ignore in structured bindings).
    for fn, _, _ in TESTS.values():
        # fn holds a function, so `fn(...)` calls it, like calling through a
        # function pointer.  bi["exe"] is the path of the built program.
        r = fn(bi["exe"], args)
        # isinstance(x, list) is a run-time type test (true when x is a
        # list).  ts18 returns a list and the other tests a single dict;
        # this line accepts both: extend() appends every element of its
        # argument to `rows` (rows.insert(rows.end(), r.begin(), r.end())),
        # and [r] first wraps the single dict in a one-element list.
        rows.extend(r if isinstance(r, list) else [r])
    # filter_rows() keeps only the rows whose test id is listed in the --ts
    # option.  Without --ts, args.ts is None (the C++ nullptr; filter_rows
    # tests it with `not`, i.e. "no filter") and every row is kept.
    rows = vc.filter_rows(rows, args.ts)
    # The JSON result document (rows, build info, subtotals) goes to stdout;
    # the same call writes a human-readable summary to stderr.
    vc.emit("ts_r2_sum.py", rows, build_info=bi)
    return 0                    # exit status 0 = success


# __name__ is a built-in variable holding the name of this module.  It equals
# "__main__" only when the file is run as a script (python3 ts_r2_sum.py),
# not when another module imports it.  This block is therefore the entry
# point: the counterpart of the C++ runtime calling main().
# sys.exit(status) ends the interpreter with that exit status, like
# std::exit(status); the status is the return value of main().
if __name__ == "__main__":
    sys.exit(main())
