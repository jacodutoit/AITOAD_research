#!/usr/bin/env python3
# The first line is the "shebang": it tells Linux to run this file with
# python3 when it is executed directly.  It is not Python code.
# The string literal below is the module "docstring": a string written as
# the very first statement of a module or function is kept as documentation
# (like a Doxygen comment) and has no effect on what the program does.

"""R3 product tests: TS16, TS17 (functional) + TS35 (C-independence, defends R3b).

Rubric R3 total = 10 marks (R3a 4 + R3b 5 here; R3c 1 in ts_r2_sum.py TS18).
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
def _produk_match(exe, name, args):
    """Run vector `name`; grade Produk with the LABEL-ANCHORED matcher (D4).

    Parameters:
      exe:  path of the built student program
      name: vector id ("V1", ...), a key of vc.VECTORS
      args: parsed command line; only args.timeout is used here

    Returns (grade, res) — only the Produk value is graded, never the
    other four results (cascade-bug fix).  grade is 'exact'/'present'/'none'
    and res is the run dict, kept so that callers can record crashes.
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
    # credited as Produk.  res["stdout"] is a dict lookup: res.at("stdout").
    # The result is one of the strings "exact", "present" or "none".
    grade = vc.match_key(res["stdout"], "produk", vc.VECTORS[name]["produk"])
    # Returning several values: `return a, b` packs them into a tuple (a
    # fixed-size sequence that may mix types: std::tuple, or a tiny struct).
    return grade, res


def ts16(exe, args):
    """Documented example: Produk = 24 (R3a, 4 marks).

    Parameters:
      exe:  path of the built student program
      args: parsed command line (args.timeout)

    Returns: one result row (a dict) for the report.
    """
    # Tuple unpacking: the helper returns the pair (grade, run dict) and the
    # two names receive its elements.
    # C++: auto [m, res] = _produk_match(exe, "V1", args);
    m, res = _produk_match(exe, "V1", args)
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
    return vc.row("TS16", "R3a", 4 if ok else 0, 4,
                  "pass" if ok else "fail",
                  # `%` formats a string like printf; %s is replaced by the
                  # grade.  Precedence: % binds tighter than
                  # `... if ... else ...`, so this argument reads
                  #   ok ? "V1 Produk 24 (" + m + ")" : "24 not evidenced"
                  "V1 Produk 24 (%s)" % m if ok else "24 not evidenced",
                  # `faulted=faulted` is a keyword argument.  row() collects
                  # such extras in its `**extra` parameter (a dict filled
                  # with the keyword arguments) and copies them into the
                  # row, so the row gets an extra key "faulted".
                  # feedback_af.py uses it to say "the program crashed"
                  # instead of "wrong value".
                  faulted=faulted)


def ts17(exe, args):
    """Additional vectors V2, V3, V6 (R3b, 5 marks).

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
        g, res = _produk_match(exe, n, args)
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
    return vc.row("TS17", "R3b", awarded, 5, status, detail,
                  observed=observed, faulted=faulted)


def ts35(exe, args):
    """Product independent of C (defends R3b).

    Both runs must FINISH (D2 crashed-defence rule):
      * crash/timeout on either run -> 'skip' (not evidenced).  The crash
        is already charged by TS20/TS38 — e.g. a modulus SIGFPE on the
        probe must NOT be read as "Produk depends on C";
      * both finished -> Produk must be 24 with C=5 and with C=100.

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
    # as the extra key "probe" and quoted in the student feedback.
    probe = "A=6, B=4, C=100"
    # Run 1: the documented example (A=6, B=4, C=5).
    base = vc.run_program(exe, vc.vector_stdin(v1), timeout=args.timeout)
    # Run 2: the same A and B, but C=100.  This input is not in the vector
    # table, so the input text is written out literally ("\n" is the newline
    # that follows the third number).  C is not an operand of A*B, so Produk
    # must still be 24.
    alt = vc.run_program(exe, "6 4 100\n", timeout=args.timeout)
    # `or` is the short-circuiting C++ ||.
    if not vc.clean_run(base) or not vc.clean_run(alt):
        why = []                    # one reason per run that did not finish
        # fault() returns a short reason such as "timeout" or
        # "killed by signal 8".  "basis" and "toets" are Afrikaans for the
        # base run and the test run.  `+` on strings concatenates them.
        if not vc.clean_run(base):
            why.append("basis: " + vc.fault(base))
        if not vc.clean_run(alt):
            why.append("toets: " + vc.fault(alt))
        # A defence row carries max = 0 and never adds marks.  vpl_report.py
        # reacts only to status "fail"; a "skip" is shown to the student as
        # an informational note ("not evidenced") and deducts nothing.  A
        # crash on the probe is therefore never read as "Produk depends on
        # C" — the crash itself is charged elsewhere (TS20/TS38).
        return vc.row("TS35", "R3b", 0, 0, "skip",
                      "not evidenced: " + "; ".join(why),
                      skip_reason="fault", probe=probe)
    # Both runs finished: Produk must be 24 with C=5 and with C=100.
    m1 = vc.match_key(base["stdout"], "produk", 24)
    m2 = vc.match_key(alt["stdout"], "produk", 24)
    # `and` is the short-circuiting C++ &&.
    if vc.matched(m1) and vc.matched(m2):
        # Two string literals written one after the other are glued into one
        # string at compile time (C++ does the same with adjacent literals).
        return vc.row("TS35", "R3b", 0, 0, "pass",
                      "Produk independent of C: 24 with C=5 and C=100 "
                      "(defended)", probe=probe)
    # The defence FAILED.  vpl_report.py then sets the rubric item named by
    # the row's sub_item (R3b) to 0 marks.  The extra keys only keep the
    # evidence in the JSON: "defense" repeats the item name, "c5" and
    # "c100" hold the two grades.
    return vc.row("TS35", "R3b", 0, 0, "fail",
                  "Produk depends on C -> R3b = 0 applies",
                  defense="R3b", c5=m1, c100=m2, probe=probe)


# A module-level dict; the upper-case name is the convention for a constant.
# It maps the test id to a 3-tuple (function, rubric sub-item, max marks).
# C++: std::map<std::string,
#               std::tuple<Row (*)(std::string, Args), std::string, int>>
# The first element is the function OBJECT itself: `ts16` without
# parentheses does not call the function, it is a function pointer.  main()
# walks this table, so the tests run in the order written here.
# The sub-item and max columns are used ONLY when the build fails, to write
# one "not_run" row per test; in a normal run every test function names the
# sub-item and maximum in its own row.  TS35 has max 0: it is a defence row.
TESTS = {
    "TS16": (ts16, "R3a", 4),
    "TS17": (ts17, "R3b", 5),
    "TS35": (ts35, "R3b", 0),
}


def main():
    """Build the submission, run every test of this family, print the rows.

    Parameters: none (the command line is read by argparse from sys.argv).

    Returns: the process exit status — 1 when the build failed, else 0.
    """
    # common_parser() returns an argparse command-line parser that already
    # knows the options shared by all family scripts: the submission
    # directory (a positional argument), --support, --ts and --timeout.
    ap = vc.common_parser("R3 product (TS16, TS17, TS35)")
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
        vc.emit("ts_r3_product.py",
                vc.not_run_rows("ts_r3_product.py",
                                [(ts, v[1], v[2]) for ts, v in TESTS.items()],
                                "build failed at stage: %s" % bi["stage"]),
                build_info=bi)
        return 1                # non-zero exit status: nothing was marked

    # C++: std::vector<Row> rows;
    #      for (auto& [ts, tup] : TESTS)
    #          rows.push_back(std::get<0>(tup)(bi["exe"], args));
    # A "list comprehension" builds the list in one expression: the element
    # expression `fn(bi["exe"], args)` comes FIRST, then the loop.
    # `for fn, _, _ in TESTS.values()` iterates over the dict's values (the
    # 3-tuples) and unpacks each into three names; `_` is the customary name
    # for a value that is deliberately ignored (C++: std::ignore in
    # structured bindings).  `fn(...)` calls the function stored in the
    # tuple, like calling through a function pointer; bi["exe"] is the path
    # of the built program.  Every test in this family returns ONE row, so
    # no list/dict distinction (as in ts_r2_sum.py) is needed here.
    rows = [fn(bi["exe"], args) for fn, _, _ in TESTS.values()]
    # filter_rows() keeps only the rows whose test id is listed in the --ts
    # option.  Without --ts, args.ts is None (the C++ nullptr; filter_rows
    # tests it with `not`, i.e. "no filter") and every row is kept.
    rows = vc.filter_rows(rows, args.ts)
    # The JSON result document (rows, build info, subtotals) goes to stdout;
    # the same call writes a human-readable summary to stderr.
    vc.emit("ts_r3_product.py", rows, build_info=bi)
    return 0                    # exit status 0 = success


# __name__ is a built-in variable holding the name of this module.  It equals
# "__main__" only when the file is run as a script (python3 ts_r3_product.py),
# not when another module imports it.  This block is therefore the entry
# point: the counterpart of the C++ runtime calling main().
# sys.exit(status) ends the interpreter with that exit status, like
# std::exit(status); the status is the return value of main().
if __name__ == "__main__":
    sys.exit(main())
