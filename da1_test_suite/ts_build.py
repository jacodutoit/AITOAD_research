#!/usr/bin/env python3
# "Shebang": only used when this file is EXECUTED directly (./ts_build.py);
# it must stay on line 1, so no comment may be written above it.  The suite
# runs it with `python3 file.py`, where the shebang is ignored.
"""TS01 — T1 Build gate (rubric S1a).

Assembles + links the submission. A failure is data, not an exception:
the 40% cap rule is applied by the harness, not here.
"""

# C++: `import sys` loads the sys module (sys.exit, sys.argv);
# `import vpl_common as vc` is a NAMESPACE ALIAS (`namespace vc =
# vpl_common;`) so the shared helpers are called as vc.build(...), vc.row(...).
import sys

import vpl_common as vc


def main():
    """Assemble + link the submission and report the build as one row.

    This family has exactly one test (TS01): a student program that does
    not build cannot be run at all, so vpl_report.py's build gate zeroes
    the whole automated component for such a submission, and the DA1 rule
    (such submissions are capped at 40%) is quoted in the Afrikaans
    feedback — both handled outside this script, see the `cap_rule` key
    below.

    Parameters: none — the command line is parsed from sys.argv.

    Returns:
      int — 1 when the build failed (so the script's exit status tells a
            caller something went wrong), 0 when it succeeded.
    """
    # argparse setup (vc.common_parser): a positional `submission` directory
    # plus --support / --ts / --timeout; parse_args() returns a namespace
    # object, i.e. args.submission, args.support, ... (C++: a struct that
    # argparse fills from argv).
    ap = vc.common_parser("T1 build gate: assemble + link the submission")
    args = ap.parse_args()

    # vc.build() runs the three steps nasm_prog -> nasm_io -> ld and
    # returns a dict {"ok": bool, "stage": str|None, "log": str, "exe": path}.
    # `bi["ok"]` is a dict key lookup (C++: bi.at("ok")).
    bi = vc.build(args.submission, args.support)

    # if/else picks which one-element list of rows is built: 5/5 marks and
    # status "pass" when the build worked, 0/5 and "fail" otherwise, with
    # the nasm/ld output attached under the extra row key `log` so the
    # lecturer can read the assembler's error message.
    if bi["ok"]:
        rows = [vc.row("TS01", "S1a", 5, 5, "pass", "assemble + link OK")]
    else:
        rows = [vc.row("TS01", "S1a", 0, 5, "fail",
                       "build failed at stage: %s" % bi["stage"],
                       log=bi["log"])]

    rows = vc.filter_rows(rows, args.ts)   # honour --ts (no-op without it)
    # emit(): the JSON document goes to stdout, a human summary to stderr;
    # extra= adds a TOP-LEVEL key to that document (not to the rows).
    vc.emit("ts_build.py", rows, build_info=bi,
            extra={"cap_rule": "TS01 fail => automated = 0, 40% cap applies"})
    # Ternary (C++ `cond ? 0 : 1`): the process exit status mirrors the build.
    return 0 if bi["ok"] else 1


if __name__ == "__main__":
    # Runs only when this file is the program started (the string
    # "__name__" equals "__main__" then, but not when it is imported);
    # sys.exit(status) sets the process exit code (0 = ok, 1 = failure).
    sys.exit(main())
