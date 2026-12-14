#!/usr/bin/env python3
# "Shebang": only used when this file is EXECUTED directly (./ts_liveness.py);
# it must stay on line 1, so no comment may be written above it.  The suite
# runs it with `python3 file.py`, where the shebang is ignored.
"""T8 robustness/liveness tests: TS38–TS39 (rubric S1b, S1c) + V7 flag.

The oracle is the *absence* of faults: no signals, no timeout, clean exit.

V7 POLICY (agreed, see 07.Test_specifications.md note 6):
  vector V7 (0 0 0) is EXCLUDED from scoring — students are not expected to
  validate user input at this stage, so a div-by-zero caused by the *user*
  entering C=0 must not lose marks. The outcome is still recorded as a flag
  row referencing misconceptions M15/M38. A fault on any OTHER vector is a
  programming fault (wrong register load etc.) and is charged normally.
"""

# C++: `import sys` loads sys (sys.argv, sys.exit); `import vpl_common as
# vc` is a NAMESPACE ALIAS (`namespace vc = vpl_common;`) for the shared
# helpers — VECTORS (the input-vector catalogue), run_program(), row()...
import sys

import vpl_common as vc

# Module-level constant (C++: const std::vector<std::string> SWEEP): the
# vectors every scored run sweeps over.  Iterating a dict yields its KEYS
# in insertion order, so this reads "every vector id except V7" — the V7
# policy from the module docstring, applied once and shared by all runs.
SWEEP = [n for n in vc.VECTORS if n != "V7"]


def main():
    """Run the program on every scored vector and record whether it survives.

    TS38 (S1b, 1 mark): no crash, no hang on any vector except V7.
    TS39 (S1c, 1 mark): every run that finished exited with status 0.
    The third row (TS38f) is a flag row: the V7/C=0 outcome, recorded
    only — the policy says it never deducts.

    Parameters: none (the command line comes from sys.argv).

    Returns:
      int — 1 when the build failed, 0 when the sweep ran.
    """
    # argparse: positional `submission` plus --support/--ts/--timeout.
    ap = vc.common_parser("T8 robustness/liveness (TS38, TS39) — V7 excluded from scoring")
    args = ap.parse_args()

    bi = vc.build(args.submission, args.support)
    # `spec` is the table vc.not_run_rows() expects: a list of TUPLES
    # (test id, rubric code, maximum) — the same information as the
    # TESTS dicts in the other families, but shaped for this one call.
    # Note the third id "TS38f" and its code "M15/M38": not a rubric item
    # but a misconception code, and max 0 (a flag carries no marks).
    spec = [("TS38", "S1b", 1), ("TS39", "S1c", 1), ("TS38f", "M15/M38", 0)]

    if not bi["ok"]:
        # Build failed -> every test becomes a "not_run" row at 0 marks
        # (here `spec` needs no filtering: it already lists only these three).
        vc.emit("ts_liveness.py",
                vc.not_run_rows("ts_liveness.py", spec,
                                "build failed at stage: %s" % bi["stage"]),
                build_info=bi)
        return 1

    # Chained assignment of two EMPTY lists (C++: std::vector<X> faults, ...;
    # std::vector<Y> exit_codes;): `faults` collects one description per
    # run that crashed or hung, `exit_codes` pairs (vector, exit status)
    # for the runs that completed.
    faults, exit_codes = [], []
    # for name in SWEEP: name takes each vector id except "V7".
    for name in SWEEP:
        res = vc.run_program(bi["exe"], vc.vector_stdin(vc.VECTORS[name]),
                             timeout=args.timeout)
        # Three mutually exclusive outcomes of a run (if / elif / else):
        #   timed_out True  -> the program hung and the harness killed it
        #   signal != None  -> killed by a signal (SIGFPE 8 = divide by
        #                      zero, SIGSEGV 11 = bad memory access, ...)
        #   otherwise       -> it ran to an end; its exit status is kept
        if res["timed_out"]:
            # printf-style % formatting: %s = the vector name, %.0f = the
            # float args.timeout printed with ZERO decimals ("5s").
            faults.append("%s: timeout (>%.0fs)" % (name, args.timeout))
        elif res["signal"] is not None:
            # `%d` needs an int; res["signal"] is None for a clean exit,
            # which is exactly why the branch tests `is not None`
            # (C++: ptr != nullptr) before formatting it.
            faults.append("%s: killed by signal %d" % (name, res["signal"]))
        else:
            exit_codes.append((name, res["exit_code"]))   # a 2-tuple

    # V7: record only — never deducts (policy)
    # A separate run, deliberately NOT part of SWEEP: whatever happens here
    # must never reach `faults`, so V7 can never cost a mark.
    v7 = vc.run_program(bi["exe"], vc.vector_stdin(vc.VECTORS["V7"]),
                        timeout=args.timeout)
    # One of three possible note strings (if / elif / else again).
    if v7["timed_out"]:
        v7_note = "V7: timeout"
    elif v7["signal"] is not None:
        # A backslash at the end of a line continues the statement onto the
        # next one (C++: semicolons aside, think of a long expression), and
        # the two adjacent string literals are joined by Python first, so
        # the single % v7["signal"] fills the one %d placeholder.
        v7_note = "V7: divides by zero on C=0 input (signal %d) — NOT penalised" \
                  % v7["signal"]
    else:
        v7_note = "V7: terminates without fault on C=0 input"

    # TS38: the scored liveness test.  `if faults:` is truthiness — a
    # non-empty list is true, so ANY fault flips the row to 0/1 "fail".
    rows = []
    if faults:
        rows.append(vc.row("TS38", "S1b", 0, 1, "fail",
                           "; ".join(faults), faults=faults))
    else:
        rows.append(vc.row("TS38", "S1b", 1, 1, "pass",
                           "all %d runs clean (V7 excluded)" % len(SWEEP)))

    # TS39: exit statuses.  List comprehension with UNPACKING in the for
    # clause (each element is a (name, code) pair) and a filter:
    # keep the runs whose status was not 0.  `c != 0` also covers the
    # format: "%s=%s" prints e.g. "V3=1".
    bad_exits = ["%s=%s" % (n, c) for n, c in exit_codes if c != 0]
    if bad_exits:
        rows.append(vc.row("TS39", "S1c", 0, 1, "fail",
                           "non-zero exit: " + ", ".join(bad_exits)))
    elif exit_codes:
        # At least one run completed (non-empty list) and none of them
        # returned a non-zero status.
        rows.append(vc.row("TS39", "S1c", 1, 1, "pass",
                           "exit status 0 on all completed runs"))
    else:
        # Nothing ever completed: every run crashed or timed out, so there
        # is no evidence of a clean exit and TS39 cannot be passed.
        rows.append(vc.row("TS39", "S1c", 0, 1, "fail", "no run completed"))

    # The V7 outcome, recorded as an observation: status "flag" and
    # max 0 mean vpl_report.py shows it to the marker but awards nothing;
    # `misconception_record=True` is an extra flag the feedback keys on.
    rows.append(vc.row("TS38f", "M15/M38", 0, 0, "flag", v7_note,
                       misconception_record=True))

    rows = vc.filter_rows(rows, args.ts)   # honour --ts, else keep all
    vc.emit("ts_liveness.py", rows, build_info=bi)
    return 0                          # 0 = success exit status


if __name__ == "__main__":
    # Runs only when this file is the program started (not when imported);
    # sys.exit(status) sets the process exit code (0 = ok, 1 = failure).
    sys.exit(main())
