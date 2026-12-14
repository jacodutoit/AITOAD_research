#!/usr/bin/env python3
# "Shebang": only used when this file is EXECUTED directly
# (./da1_test_suite/run_all.py); it must stay on line 1, so no comment may
# be written above it.
"""Driver: run the whole DA1 test suite over a tree of student submissions.

LOCAL TOOL for the lecturer — this file is not uploaded to the VPL server.

Walks the given root for every prog.asm (at any depth), runs all 9 family
scripts on each, and prints the full output with a header naming the file
it belongs to.

Usage:
    python3 da1_test_suite/run_all.py submissions/            # whole tree
    python3 da1_test_suite/run_all.py submissions/XYZ/1234     # one submission
    python3 da1_test_suite/run_all.py submissions/ --json     # include JSON docs
    python3 da1_test_suite/run_all.py submissions/ --ts TS25   # only that test

Output per submission:
    === S01: path/to/prog.asm ===
    -- ts_build.py ...
    <full script output (human summary; + JSON with --json)>
    TOTAL 87.0/87.0
followed by a grand summary table at the end.

Note: scripts write build artefacts (prog.o, IO32Linux.o, prog) beside each
prog.asm, so run them on copies (e.g. an extracted zip), not master files.
"""

# C++: `import x` loads a module, like #include <header>: nothing leaks into
# this file's namespace, every function is reached through its name with a
# dot (argparse.ArgumentParser, json.dumps, os.path.join, sys.stderr).
import argparse    # command-line parsing (a ready-made getopt)
import json        # JSON encoding: json.dumps(dict) -> text
import os          # file paths and directories (<filesystem>)
# `import subprocess` (child programs: std::system / fork+exec) is loaded but
# NOT USED in this file — the nine family scripts are launched by
# vc.run_family() inside vpl_common.
import subprocess  # start child programs (std::system / fork+exec)
import sys         # sys.path, sys.argv, sys.stderr, sys.exit

# Make the modules that live NEXT TO THIS FILE importable no matter which
# directory the script was started from: sys.path is the list of directories
# Python searches for modules (C++: the include/link path), and insert(0, ...)
# puts ours at the FRONT so it wins.  It must therefore run BEFORE the two
# imports below, which is why those imports sit in the middle of the file.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Both imports are deliberately NOT at the top of the file (E402), which
# the `# noqa: E402` comments tell the flake8 linter to ignore.  Keep those
# trailing comments exactly as they are — do not append text to them.
#   vc = vpl_common  (namespace alias): helpers, VECTORS, run_family()
#   vr = vpl_report  (namespace alias): aggregate() and the report renderer
import vpl_common as vc  # noqa: E402
import vpl_report as vr  # noqa: E402

# The directory holding this script, as an absolute path: __file__ is this
# file's path, os.path.abspath() makes it absolute, os.path.dirname() drops
# the file name.  Used to find the family scripts regardless of the CWD.
HERE = os.path.dirname(os.path.abspath(__file__))
# C++: const std::vector<std::string> SCRIPTS = {...};
# The file names (without ".py") of the nine family scripts, run in this
# order — the same list vpl_report.py uses to collect rows in the harness.
SCRIPTS = ["ts_build", "ts_static", "ts_liveness", "ts_r1_input", "ts_r2_sum",
           "ts_r3_product", "ts_r4_divmod", "ts_r5_average", "ts_r6_output"]


def find_submissions(root):
    """All directories directly containing a prog.asm, sorted, any depth.

    Parameters:
      root: path to search — a folder, one submission directory, or a
            direct path to a prog.asm file.

    Returns:
      list[str] — absolute directory paths, one per submission found,
                  sorted alphabetically; [] when there is none.
    """
    root = os.path.abspath(root)          # normalise and make absolute
    if os.path.isfile(root):                 # allow passing prog.asm itself
        # A file was named: its submission is the directory holding it.
        return [os.path.dirname(root)]
    direct = os.path.join(root, "prog.asm")  # root itself a submission?
    if os.path.isfile(direct):
        return [root]
    found = []                                # std::vector<std::string>
    # os.walk(root) is a GENERATOR (a lazy C++ range): it yields one triple
    # (dirpath, dirnames, filenames) per directory as it descends the tree.
    # The two unpacked names are plain str lists; dirnames is the list of
    # SUB-directories of dirpath, which os.walk consults AFTER the loop body.
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()                       # in-place sort (std::sort) —
                                              # deterministic visit order
        if "prog.asm" in filenames:           # `in` on a list = contains
            found.append(dirpath)
            # Slice assignment `dirnames[:] = []` REPLACES THE LIST'S CONTENTS
            # IN PLACE (the list object os.walk still holds).  Emptying it
            # stops the descent: a submission directory's own sub-folders
            # (build artefacts, …) are never searched for another prog.asm.
            dirnames[:] = []                 # don't descend past a submission
    return sorted(found)                     # sorted() returns a NEW list


def run_one(subdir, args):
    """Run all scripts on one submission; print output, return totals.

    Parameters:
      subdir: directory holding this student's prog.asm.
      args:   the parsed command line of run_all.py (args.ts, args.support,
              args.timeout are forwarded to every family script, and
              args.json decides whether the full JSON document is printed).

    Returns:
      tuple(str, str, float, float, list[str]) — (submission id "S01",
      path, marks awarded (later: after defences/cap), the max it was
      compared against, and the names of scripts whose JSON was broken).
    """
    # The submission id counts up per call: `run_one.counter` is an
    # ATTRIBUTE stored on the function OBJECT itself — a static member in
    # C++ terms (there are no class-level variables in a plain function).
    # It is initialised at module level (run_one.counter = 0) after the
    # def; `+= 1` is the compound assignment.
    sid = "S%02d" % (run_one.counter + 1)   # %02d = integer, padded to 2 digits
    run_one.counter += 1
    prog = os.path.join(subdir, "prog.asm")

    # Pure console decoration: an empty line, a 78-character rule, the
    # header, another rule.  print() writes to sys.stdout by default.
    print()
    print("=" * 78)                        # a string * int = repeated text
    print("=== %s: %s" % (sid, prog))
    print("=" * 78)

    # One float accumulator per total, a list of names of broken scripts and
    # one list of per-script result dicts (see the run_family contract).
    awarded = maxed = 0.0                  # chained assignment: both 0.0
    errors = []
    fam = []
    # `for s in SCRIPTS` walks the file-name list; each script is started as
    # its OWN process by vc.run_family() (subprocess inside vpl_common), so
    # a crash of one family cannot take this driver down.
    for s in SCRIPTS:
        # vc.run_family returns {"name", "doc" (parsed JSON or None),
        # "stderr", "error"}.  The keywords name the parameters of
        # run_family (like C++ designated initialisers / named args).
        r = vc.run_family(subdir, os.path.join(HERE, s + ".py"),
                          ts=args.ts, support=args.support,
                          timeout=args.timeout)
        fam.append(r)

        # .strip() trims surrounding whitespace (C++: erase leading and
        # trailing whitespace); an all-whitespace stderr is "nothing to show".
        print("\n-- %s.py" % s)
        if r["stderr"].strip():
            print(r["stderr"].rstrip())     # rstrip() = drop the trailing \n
        doc = r["doc"]
        if doc is None:
            # The child printed no parseable JSON (see run_family): record
            # the script name and tell the lecturer.
            errors.append(s)
            print("!! %s: %s" % (s, r["error"]))
        else:
            # The document's "totals" entry is {"awarded": float, "max":
            # float} — pre-routing totals, i.e. before defences and caps.
            awarded += doc["totals"]["awarded"]
            maxed += doc["totals"]["max"]
            if args.json:
                # json.dumps(dict) -> a JSON string; ensure_ascii=False keeps
                # accented characters as-is, indent=2 pretty-prints it.
                print(json.dumps(doc, ensure_ascii=False, indent=2))

    print("\nTOTAL (per-script, pre-routing) %.1f/%.1f" % (awarded, maxed))
    try:
        # vr.aggregate() applies THE marking rules (build gate, defence rows,
        # the 87-mark cap) to the nine documents collected in `fam`.
        # try/except = C++ try/catch: any exception (bad data in a document)
        # lands here instead of aborting the whole run.
        agg = vr.aggregate(fam)
        print("AUTOMATED (after defences/cap)  %.1f/87" % agg["awarded"])
        awarded = agg["awarded"]        # rebind the totals to the real ones
        maxed = 87.0
    except Exception as e:
        # %r prints the REPR (quoted, escaped form) of the exception.
        print("!! aggregate failed: %r" % e)
    if errors:
        print("!! scripts with broken output: " + ", ".join(errors))
    return sid, subdir, awarded, maxed, errors   # tuple of five


# Module-level initialisation of the function attribute used as a counter
# (must happen before main() runs, i.e. before any call to run_one).
run_one.counter = 0


def main():
    """Parse the command line, run every submission, print the grand summary.

    Parameters: none — argparse reads sys.argv.

    Returns:
      int — 1 when no prog.asm was found at all, 0 otherwise (0 also when
            individual submissions failed: their marks are already reported).
    """
    # argparse: a ready-made command-line parser (C++: a getopt wrapper).
    ap = argparse.ArgumentParser(
        description="Run every DA1 test script on every submission under ROOT")
    ap.add_argument("root",
                    help="folder to search for prog.asm (or one submission dir)")
    # action="store_true" means a plain FLAG: args.json is False when the
    # option is absent and True when `--json` is given (a bool default).
    ap.add_argument("--json", action="store_true",
                    help="also print each script's full JSON document")
    ap.add_argument("--ts", default=None,
                    help="run only this test in every script, e.g. TS25")
    ap.add_argument("--support", default=None,
                    help="directory with IO.inc / IO32Linux.asm")
    ap.add_argument("--timeout", type=float, default=None)
    args = ap.parse_args()          # reads sys.argv -> namespace object

    subs = find_submissions(args.root)
    if not subs:
        # An empty list is falsy, so `if not subs` = "nothing found".
        # print(..., file=sys.stderr) redirects this line to STDERR instead
        # of stdout (C++: std::cerr << ...).
        print("no prog.asm found under %s" % args.root, file=sys.stderr)
        return 1
    print("Found %d submission(s) under %s" % (len(subs), args.root))

    # List comprehension: run_one() is called for each directory (it PRINTS
    # as it goes) and its 5-tuple is collected, so `results` is a list of
    # tuples (C++: std::vector<std::tuple<...>>).
    results = [run_one(d, args) for d in subs]

    print()
    print("=" * 78)
    print("GRAND SUMMARY (%d submissions, automated max = 87)" % len(results))
    print("=" * 78)
    # TUPLE UNPACKING in the for header (C++ structured bindings):
    # each element of results is a 5-tuple, taken apart into five names.
    for sid, path, aw, mx, errs in results:
        # printf-style layout: %6.1f = float, right-aligned in 6 columns;
        # %-5.1f = left-aligned (the leading -) in 5 columns.  The last %s
        # is the error list: `+` binds tighter than the conditional, so it
        # reads ("  !! " + ",".join(errs)) if errs else "".
        print("%s  %6.1f/%-5.1f  %s%s"
              % (sid, aw, mx, path,
                 "  !! " + ",".join(errs) if errs else ""))
    # Submissions with the FULL automated mark: `_` is the throwaway name
    # for the two tuple fields that are not needed (path and errors), and
    # `if aw == mx and mx == 87` requires the true maximum, so a failed
    # aggregate (maxed = 87.0 but awarded clipped) still counts correctly.
    full = [sid for sid, _, aw, mx, _ in results if aw == mx and mx == 87]
    print("\nfull automated marks (%d): %s"
          % (len(full), " ".join(full) if full else "none"))
    return 0


if __name__ == "__main__":
    # Run only when this file is the program started (not when imported);
    # sys.exit(status) sets the process exit code (0 = ok, 1 = failure).
    sys.exit(main())
