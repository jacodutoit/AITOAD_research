#!/usr/bin/env python3
# "Shebang": when the file is executed directly, Linux starts
# /usr/bin/env python3, which looks the interpreter up in $PATH.  It must
# stay on line 1 to work; it is not used when the file is imported.
# The triple-quoted string below is the module DOCSTRING: the first statement
# of a module (or of a function).  Python stores it in __doc__ and otherwise
# ignores it, so it is documentation, exactly like a comment.
"""Shared helpers for the DA1 Python test scripts.

This module contains:
  * the input vector catalogue (single source of truth, transcribed from
    07.Test_specifications.md section 2),
  * build()  - assemble + link a student submission,
  * run_program() - run the built program with piped stdin and a timeout,
  * parse helpers for student stdout,
  * result-row / JSON emission helpers (the output contract for the harness).

No script in this suite computes a final grade; each returns per-test credit
against its rubric sub-item.  Aggregation, the 40% cap rule and VPL output
formatting live in vpl_report.py / vpl_evaluate.sh (the harness).

How the other scripts use this module: each one starts with
`import vpl_common as vc` and calls the helpers through the short name vc.
The dynamic family scripts all follow one skeleton (ts_static.py is the
exception: it reads the source instead of building):

    args = vc.common_parser("...").parse_args()       # command line
    bi   = vc.build(args.submission, args.support)    # nasm + ld
    # build failed    -> rows = vc.not_run_rows(...) for every test
    # build succeeded -> rows = [one vc.row(...) per test]
    rows = vc.filter_rows(rows, args.ts)              # honour --ts
    vc.emit("ts_xxx.py", rows, build_info=bi)         # JSON + summary
"""

# C++: `import json` is the counterpart of `#include <json>`: it loads a
# module and binds its name.  Nothing is pulled into the global namespace (no
# `using`), so every function is reached through its module name with a dot:
# json.dump, os.path.join, re.compile, subprocess.run, sys.stderr.
#   json        encode / decode JSON text (json.dump, json.loads)
#   os          file paths, environment variables, current directory
#   re          regular expressions (the std::regex of Python)
#   subprocess  start child programs and capture their output
#   sys         interpreter details: sys.argv, sys.stdout, sys.stderr, sys.exit
import json
import os
import re
import subprocess
import sys

# C++: const double DEFAULT_TIMEOUT = 5.0;
# A module-level constant: visible to every function in this file and to the
# scripts that import it (vc.DEFAULT_TIMEOUT).  No type is written - a Python
# variable is only a NAME bound to a value, and the value carries the type.
# Upper case is a convention meaning "treat me as a constant"; Python itself
# has no const.
DEFAULT_TIMEOUT = 5.0  # seconds, per run (spec: timeout at 5 s per run)

# ---------------------------------------------------------------------------
# Input vector catalogue (07.Test_specifications.md, section 2)
# ---------------------------------------------------------------------------
# C++: std::map<std::string, std::map<std::string, int>> VECTORS = {...};
# A dict literal is {key: value, ...} - the map of Python.  This one is two
# levels deep: each vector name ("V1".."V8") maps to a NESTED dict of ints,
# i.e. like a small struct with named int fields per vector.  A dict keeps
# its insertion order, so iterating VECTORS yields V1..V8 in spec order.
# Per vector: "A", "B", "C" are the three integers the program must read
# from stdin; "som", "produk", "deel", "mod", "gem" are the five expected
# results (KEYS below fixes the output order).  Values transcribed from
# 07.Test_specifications.md section 2 - the single source of truth.
# Notes: V7 is the all-zero vector (input validation is NOT required of
# students, so V7 never deducts marks); V8 stresses 32-bit arithmetic:
# A*B = 46340*46341 = 2147441940, just below 2^31, and its deel/mod come
# from dividing that product by C = 100000 (21474 remainder 41940).
VECTORS = {
    "V1": {"A": 6,      "B": 4,     "C": 5,     "som": 15,     "produk": 24,
           "deel": 4,   "mod": 4,   "gem": 5},
    "V2": {"A": 1,      "B": 1,     "C": 1,     "som": 3,      "produk": 1,
           "deel": 1,   "mod": 0,   "gem": 1},
    "V3": {"A": 10,     "B": 3,     "C": 4,     "som": 17,     "produk": 30,
           "deel": 7,   "mod": 2,   "gem": 5},
    "V4": {"A": 2,      "B": 3,     "C": 100,   "som": 105,    "produk": 6,
           "deel": 0,   "mod": 6,   "gem": 35},
    "V5": {"A": 5,      "B": 5,     "C": 5,     "som": 15,     "produk": 25,
           "deel": 5,   "mod": 0,   "gem": 5},
    "V6": {"A": 3,      "B": 7,     "C": 2,     "som": 12,     "produk": 21,
           "deel": 10,  "mod": 1,   "gem": 4},
    "V7": {"A": 0,      "B": 0,     "C": 0,     "som": 0,      "produk": 0,
           "deel": 0,   "mod": 0,   "gem": 0},
    "V8": {"A": 46340,  "B": 46341, "C": 100000, "som": 192681, "produk": 2147441940,
           "deel": 21474, "mod": 41940, "gem": 64227},
}

# Five result keys in documented output order (07, R6b)
# C++: const std::vector<std::string> KEYS = {...};  A list literal is a
# std::vector.  The ORDER is part of the contract: every positional fallback
# (parse_results, match_key tier 2) reads and writes values in this order.
KEYS = ["som", "produk", "deel", "mod", "gem"]


def vector_stdin(v):
    """Stdin text for one vector: the three inputs, newline-terminated.

    Purpose: turn a VECTORS entry into exactly the text the program reads.
    Parameters: v - one vector dict from VECTORS ({"A": 6, "B": 4, ...}).
    Returns: str, e.g. "6 4 5\\n" for V1 - three decimal numbers, one line.
    """
    # C-style string formatting, the printf idiom: "%d %d %d\n" means three
    # decimal integers separated by spaces and terminated by a newline
    # (f-strings are the modern alternative; this is what the file uses).
    # v["A"] = lookup by string key in the dict; a missing key raises
    # KeyError, which behaves like map::at (std::map::operator[] would
    # silently insert a zero instead, so this is the stricter form).
    return "%d %d %d\n" % (v["A"], v["B"], v["C"])


def expected_list(vec):
    """Expected five result values in documented output order for vector name.

    Purpose: the oracle list a value test compares the student's output with.
    Parameters: vec - vector name, e.g. "V1".
    Returns: list of five ints, e.g. expected_list("V1") -> [15, 24, 4, 4, 5].
    """
    v = VECTORS[vec]
    # C++: std::vector<int> out;
    #      for (const auto& k : KEYS) out.push_back(v.at(k));
    # A "list comprehension" builds a list in one expression: the element
    # expression `v[k]` comes FIRST, then the loop, then an optional filter
    # (there is none here).  KEYS fixes the order, so the result is always
    # [som, produk, deel, mod, gem] whatever order the dict was written in.
    return [v[k] for k in KEYS]


# ---------------------------------------------------------------------------
# Build (T1 machinery shared by every script)
# ---------------------------------------------------------------------------
def support_dir(sup=None):
    """Locate nasm_supporting_files (holds IO.inc and IO32Linux.asm).

    Order: explicit arg -> $DA1_SUPPORT_DIR -> ../nasm_supporting_files ->
    the current working directory (the VPL jail layout, where every file
    of the activity sits in the CWD).

    Parameters: sup - optional path from the --support command line (str or
                     None).
    Returns: str - an absolute directory path.  When nothing exists, the
             default is returned anyway; build() then fails with a clear
             nasm "unable to open include file" message in its log.
    """
    # `if sup:` is TRUTHINESS: None and the empty string are false, any other
    # string is true - so this means "the caller passed --support" without
    # comparing against anything.  C++: if (sup != nullptr && *sup).
    if sup:
        return os.path.abspath(sup)      # abspath = make absolute, resolve ".."
    # os.environ.get("DA1_SUPPORT_DIR") behaves like getenv(): the value as a
    # str, or None when the variable is not set (no need to test isatty or
    # errno).  `if env:` again means "the variable is set and non-empty".
    env = os.environ.get("DA1_SUPPORT_DIR")
    if env:
        return os.path.abspath(env)
    # __file__ = this file's path (cf. the preprocessor's __FILE__).
    # abspath() makes it absolute, dirname() strips the last component, so
    # `here` is the directory holding vpl_common.py (the suite directory).
    here = os.path.dirname(os.path.abspath(__file__))
    # os.path.join(a, b, ...) concatenates path components with the right
    # separator ("/"): ../nasm_supporting_files relative to the suite.
    default = os.path.abspath(os.path.join(here, "..",
                                           "nasm_supporting_files"))
    # os.path.isfile = std::filesystem::is_regular_file.  IO.inc is the
    # marker that proves this really is the support directory.
    if os.path.isfile(os.path.join(default, "IO.inc")):
        return default
    # VPL jail fallback: when the suite runs inside the activity directory,
    # every file (including IO.inc) sits in the current working directory.
    if os.path.isfile(os.path.join(os.getcwd(), "IO.inc")):
        return os.path.abspath(os.getcwd())
    # Nothing found: hand back the default path anyway - build() reports the
    # missing include file rather than this helper raising an error.
    return default


def build(subdir, sup=None):
    """Assemble + link the submission.

    Returns {"ok": bool, "stage": str|None, "log": str, "exe": str|None}.
    Stage names the failing step: 'nasm_prog', 'nasm_io', 'ld'.

    Parameters: subdir - directory holding prog.asm (str).
                sup    - optional --support directory (str or None).
    Returns: dict - "ok" is True only when all three steps exited 0; "stage"
             names the failing step (None only on success - even a missing
             nasm/ld binary reports the stage it died in, see
             FileNotFoundError below); "log" is the
             transcript of every command run; "exe" is the linked program
             path on success, None on failure.
    """
    sup = support_dir(sup)
    subdir = os.path.abspath(subdir)
    # C++: std::vector<std::pair<std::string, std::vector<std::string>>>
    # steps;  a list of TUPLES - each element is a pair (stage name, argv).
    # A tuple is a fixed-size, immutable bundle like std::tuple / a tiny
    # struct; here it holds the label and the exact command line to run.
    # Each nasm invocation: -g -F dwarf = debug info, -f elf = 32-bit ELF,
    # -I sup + os.sep = include path for IO.inc (nasm needs the trailing
    # "/" separator, which os.sep provides), -o = output object file.
    steps = [
        ("nasm_prog", ["nasm", "-g", "-F", "dwarf", "-f", "elf",
                       "-I", sup + os.sep,
                       os.path.join(subdir, "prog.asm"),
                       "-o", os.path.join(subdir, "prog.o")]),
        ("nasm_io", ["nasm", "-g", "-F", "dwarf", "-f", "elf",
                     os.path.join(sup, "IO32Linux.asm"),
                     "-o", os.path.join(subdir, "IO32Linux.o")]),
        ("ld", ["ld", "-melf_i386",
                "-o", os.path.join(subdir, "prog"),
                os.path.join(subdir, "prog.o"),
                os.path.join(subdir, "IO32Linux.o")]),
    ]
    log = []        # std::vector<std::string>: "$ cmd\noutput" chunks, one
                    # per step, joined into the final report at the end
    # The for header unpacks each tuple: C++ structured bindings would be
    # `for (auto& [stage, cmd] : steps)`.
    for stage, cmd in steps:
        try:
            # subprocess.run = fork/exec + waitpid in one call.  It waits
            # for the child, so this is a SYNCHRONOUS build.  capture_output
            # = pipe stdout and stderr instead of inheriting our terminal;
            # text=True = decode the child's bytes to str for us; timeout=60
            # kills a hung nasm/ld after 60 seconds (raises TimeoutExpired,
            # which this function does NOT catch - a hung tool would abort
            # the script, in practice impossible for nasm/ld).
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        except FileNotFoundError as e:
            # C++: try/catch.  FileNotFoundError is raised when the EXECUTABLE
            # itself ("nasm", "ld") does not exist - distinct from the child
            # running and failing (handled below via returncode).
            log.append("$ " + " ".join(cmd) + "\nERROR: " + str(e))
            # .append = push_back; " ".join(cmd) = joining a vector of
            # strings with a separator (std::accumulate with ' ').
            # str(e) formats the exception object for the report.
            return {"ok": False, "stage": stage, "log": "\n".join(log), "exe": None}
        # Record the command line and its combined output; strip() removes
        # leading/trailing whitespace so an empty step logs as just "$ cmd".
        log.append("$ " + " ".join(cmd) + "\n" + (p.stdout + p.stderr).strip())
        if p.returncode != 0:
            # The child's exit status: nasm/ld exit 0 on success.  This is
            # where student syntax errors, undefined symbols etc. stop the
            # build - the first failing stage is reported to the harness.
            return {"ok": False, "stage": stage, "log": "\n".join(log), "exe": None}
    # All three steps succeeded: the linked executable sits at subdir/prog.
    return {"ok": True, "stage": None, "log": "\n".join(log),
            "exe": os.path.join(subdir, "prog")}


# ---------------------------------------------------------------------------
# Execution (T2/T5/T8 machinery)
# ---------------------------------------------------------------------------
def run_program(exe, stdin_data, timeout=DEFAULT_TIMEOUT):
    """Run the built program with piped stdin.

    Returns {"stdout", "stderr", "exit_code", "signal", "timed_out"}.
    exit_code is None when killed by a signal or timed out.

    Parameters: exe       - path of the linked executable (str).
                stdin_data - text piped to the program's stdin (str).
                timeout   - seconds to allow (float; default DEFAULT_TIMEOUT
                            = 5 s, the spec's per-run limit).
    Returns: dict - the three "how did it end" outcomes are:
        clean exit   -> exit_code 0, signal None, timed_out False;
        crash        -> exit_code None, signal 11 (SIGSEGV), timed_out
                        False, stdout holds everything printed BEFORE the
                        crash (e.g. {'exit_code': None, 'signal': 11, ...});
        timeout      -> exit_code None, signal None, timed_out True,
                        stdout/stderr hold whatever was captured before the
                        kill (e.g. {'timed_out': True, 'exit_code': None}).
        A non-zero but normal exit gives exit_code 3 (etc.), signal None.
    """
    try:
        # subprocess.run = fork/exec + waitpid: start the child, feed it
        # stdin_data through a pipe, capture both output streams, wait.
        # input= takes BYTES, so .encode() converts the str (UTF-8) - the
        # counterpart of passing a std::string's data()/size().
        # timeout= kills the child when the seconds elapse and raises
        # TimeoutExpired, which is handled in the except block below.
        p = subprocess.run([exe], input=stdin_data.encode(),
                           capture_output=True, timeout=timeout)
        rc = p.returncode
        # Unix convention reported by Python: >= 0 is the normal exit
        # status; < 0 means "killed by signal -rc" (e.g. -11 = SIGSEGV for
        # a segmentation fault).  So the two cases are split into the
        # exit_code / signal fields, each holding None for the other case.
        return {
            # .decode("utf-8", "replace") turns the child's BYTES back into
            # a str; undecodable bytes become U+FFFD instead of raising, so
            # a student printing Latin-1 garbage cannot crash the marker.
            "stdout": p.stdout.decode("utf-8", "replace"),
            "stderr": p.stderr.decode("utf-8", "replace"),
            "exit_code": rc if rc >= 0 else None,   # conditional expression
            "signal": -rc if rc < 0 else None,      # ternary: -rc : None
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as e:
        # C++: catch (const subprocess::TimeoutExpired&).  The child has
        # already been killed by subprocess when this is raised; e.stdout /
        # e.stderr hold the partial output captured so far.
        out = e.stdout or b""     # `or`: None (nothing captured) -> b""
        err = e.stderr or b""     # b"" is the empty BYTE string
        # A timeout is neither an exit code nor a signal: all three
        # "how did it end" fields say "unknown" except timed_out=True.
        # clean_run() and fault() below read exactly these fields.
        return {
            "stdout": out.decode("utf-8", "replace"),
            "stderr": err.decode("utf-8", "replace"),
            "exit_code": None,
            "signal": None,
            "timed_out": True,
        }


def run_vector(exe, vec_name, stdin_text=None):
    """Run the program on vector vec_name (or custom stdin_text).

    Parameters: exe        - linked executable path (str).
                vec_name   - key into VECTORS, e.g. "V1" (str).
                stdin_text - optional raw stdin (str or None); when given it
                             overrides the vector (e.g. "6 4 100\n" for a
                             permutation/robustness run).
    Returns: dict - whatever run_program() returns (see its docstring).
    """
    # Conditional expression: `a if cond else b` is the C++ ternary
    # `cond ? a : b`.  The comparison is `is not None`, NOT truthiness:
    # an explicitly passed empty string "" is a legitimate stdin and must
    # not be mistaken for "no value given".
    data = stdin_text if stdin_text is not None else vector_stdin(VECTORS[vec_name])
    return run_program(exe, data)


def clean_run(res):
    """True when the run finished without fault or timeout.

    Parameters: res - a run_program() result dict.
    Returns: bool - True for a normal exit (any exit code), False when the
             run timed out or was killed by a signal.
    """
    # `not` = logical negation; `is None` compares against nullptr.
    # C++: return !res["timed_out"] && res["signal"] == nullptr;
    # An ordinary (possibly non-zero) exit still counts as clean - callers
    # that care about the exit code inspect res["exit_code"] themselves.
    return (not res["timed_out"]) and res["signal"] is None


def fault(res):
    """Short description of why a run is not clean (for detail fields).

    Parameters: res - a run_program() result dict.
    Returns: str - "timeout", "killed by signal 11", or "non-zero exit 3".
    Call this only when clean_run(res) is False; on a fully clean run the
    last branch would misleadingly say "non-zero exit 0".
    """
    # if / elif chain: the first true branch wins, the rest are skipped
    # (like early returns in a C++ function, not like fall-through switch).
    # "%d" / "%s" are printf conversions: integer / string.
    if res["timed_out"]:
        return "timeout"
    if res["signal"] is not None:
        return "killed by signal %d" % res["signal"]
    return "non-zero exit %s" % res["exit_code"]


# ---------------------------------------------------------------------------
# Output parsing
# ---------------------------------------------------------------------------
# Result-label words.  NOTE: the alternation entry for the average is the
# short "gem", not "gemiddeld".  The [A-Za-z_]* right after the alternation
# swallows the rest of "gemiddeld" anyway, and the short form guarantees that
# every captured group(1) is exactly one of the KEYS entries
# ("som", "produk", "deel", "mod", "gem").  The old "gemiddeld" entry made
# parse_results file the average under a key no caller looks up by, so the
# fully-labelled fast path in parse_results never fired for the average.
# Token by token (this is a raw string FRAGMENT, not yet a regex object -
# r"..." is the raw-string literal, the C++ R"(...)" that disables escape
# processing, so \b \w \d keep their meaning):
#   ( ... )        a CAPTURING group: its match becomes group(1) of any
#                  regex built from this fragment (m.group(1) / m[1])
#   som|produk|... alternation: match any one of these words, leftmost wins
_LABEL_WORDS = r"(som|produk|deel|mod|gem)"
# Label word, its own letters, up to 20 non-digit/non-newline chars, then an
# integer.  The tail class used to be \w* — but \w INCLUDES DIGITS, so for a
# glued label ("Modulus41940") the tail swallowed "4194" and the label was
# paired with the LAST digit only (mod -> 0), failing the V8 32-bit check.
# Letters/underscore only: "Modulus" -> tail "ulus" -> value 41940.  Kept as
# a regex for callers that only need "does this line carry a pair"; value
# attribution goes through find_pairs() below, which is separator-aware.
# Tokens of the second fragment (concatenated with + , i.e. string +
# string = concatenation, not addition of numbers):
#   [A-Za-z_]*     the rest of the label's word: zero or more letters or
#                  underscore (* = 0..unbounded; deliberately NO digits)
#   [^\n0-9]{0,20}?  the separator gap: any chars except newline and digits,
#                  0 to 20 of them, LAZILY (? = give back as little as
#                  possible so the digits are matched by the next part)
#   (-?\d+)        the value: optional minus sign, one or more digits
#                  (\d = [0-9]); this is capturing group 1
#   re.IGNORECASE  like std::regex::icase - "Som", "SOM", "som" all match
_PAIR_RE = re.compile(_LABEL_WORDS + r"[A-Za-z_]*[^\n0-9]{0,20}?(-?\d+)",
                      re.IGNORECASE)
# Public alias: no leading underscore means "part of the module's API".
# NOTE: nothing outside this file uses it today - ts_r6_output.py TS28 pairs
# through find_pairs() instead - but it documents the original pairing rule
# for any future caller that only needs "does a line carry label + number".
PAIR_RE = _PAIR_RE
# re.compile builds the std::regex ONCE, at import time; every later search
# reuses the compiled object (compiling inside a loop would be wasteful).
# "-?\d+" = optional minus + digit run: any signed integer anywhere, e.g.
# _INT_RE.findall("abc -12, 41940") -> ["-12", "41940"].
_INT_RE = re.compile(r"-?\d+")
# A number that stands completely ALONE:
#   (?<![\w])  negative LOOKBEHIND, zero-width assertion: the character
#              BEFORE the match must not be a word character ([\w] =
#              [A-Za-z0-9_] plus, in Python 3, accented letters such as
#              "ë"; it must NOT be confused with \b - here digits count as
#              word characters too).  So "x4" does not match 4.
#   -?\d+      the signed number itself
#   (?![\w])   negative LOOKAHEAD: no word character may FOLLOW it either,
#              so 4 is not found inside "244" - a fused value never
#              masquerades as one of its digits (see present_values).
_STANDALONE_WORD_INT = re.compile(r"(?<![\w])-?\d+(?![\w])")
# How far a separator-less label may reach for its value ("Modulus4").
# Plain module-level int constant (cf. DEFAULT_TIMEOUT at the top).
_PAIR_GAP = 20


def _first_sep(region):
    """Index of the first ':' or '=' in `region`, or -1.

    Parameters: region - a substring to inspect (str).
    Returns: int - 0-based offset of whichever separator comes first,
             -1 when the region contains neither (the std::string::npos
             convention is -1 here).
    """
    # str.find = std::string::find: index of the first occurrence, -1 when
    # absent (C++ uses npos, an unsigned sentinel, instead of -1).
    c = region.find(":")
    e = region.find("=")
    if c < 0:               # no ':' in the region
        return e            # -1 when there is no '=' either
    if e < 0:               # no '=' but a ':'
        return c
    return min(c, e)        # std::min: whichever separator appears first


def _claim(line, nxt, hits, i, off):
    """(absolute_position, value) that hit #i claims, or (None, None).

    The text searched starts right after the label and runs to the end of
    the label's line.  Three attribution rules, in order:

    1. after the first ':' or '=' separator, take the first standalone
       integer — "Die gemiddeld van die 3 getalle : 5" yields 5, never the
       count 3, because the 3 sits BEFORE the separator;
    2. if that same-line tail holds no integer, look at the NEXT line —
       a very common layout is "Die som is:" newline "15"; any label on
       that next line stops the search so a neighbour's value is never
       borrowed;
    3. no separator at all ("Modulus4"): first integer within _PAIR_GAP
       characters, still cut at the next label hit.

    Parameters: line - the current output line (str, no newline inside).
                nxt  - the following line, or None if there is none.
                hits - list of (start, end, key) tuples of every label
                       occurrence on `line`, sorted left to right.
                i    - index into `hits` of the label being resolved.
                off  - absolute offset of line[0] inside the whole stdout.
    Returns: tuple (int, int) - (absolute position of the value in the
             whole stdout, its value), or (None, None) when the label
             claims no value (None = nullptr: "nothing here").
    """
    # Tuple unpacking: three names bound from one tuple, like C++
    # structured bindings `auto [s, e, k] = hits[i];`  (`s` = start of the
    # label, `e` = end of the label, `k` = its KEYS name; s is unused here).
    s, e, k = hits[i]
    # Slicing `line[e:]` = std::string::substr(e): everything from the end
    # of the label to the end of the line (an omitted bound means "to the
    # end", exactly like npos in substr).
    region = line[e:]
    sep = _first_sep(region)
    if sep >= 0:
        seg = region[sep + 1:]       # text after the separator (skip 1 char)
        base = sep + 1               # seg[0] sits at this index of region
        cross = True          # the value may legitimately sit one line down
        # after a separator the number stands on its own ("Som: 15")
        int_re = _STANDALONE_WORD_INT
    else:
        seg = region[:_PAIR_GAP]     # s[:n] = first n chars (substr(0, n))
        base = 0
        cross = False
        # no separator: the number may be glued to the label's own word
        # ("Deel antwoord4", "Modulus41940") — take the first digit run
        int_re = _INT_RE
    # cut the segment at the next label hit that lies inside it
    stop = len(seg)
    # range(a, b) = the C-style for (int j = a; j < b; ++j): here the label
    # hits that come AFTER this one on the same line.
    for j in range(i + 1, len(hits)):
        rel = hits[j][0] - e          # next label's offset measured from seg[0]
        if rel > base and rel - base < stop:
            stop = rel - base         # shrink the search window, never borrow
    seg = seg[:stop]
    # re.search = std::regex_search: first match ANYWHERE in the string,
    # None when there is none (unlike re.match, which is anchored at 0).
    m = int_re.search(seg)
    if m:
        # m.start() = offset of the match inside seg; adding base, e and
        # off converts it to an absolute position in the whole stdout.
        # int(m.group()) parses the matched TEXT (group 0 = whole match);
        # Python ints are arbitrary precision, so no overflow is possible.
        return off + e + base + m.start(), int(m.group())
    if not cross or nxt is None:
        return None, None
    # value on the following line: stop at any label that line starts with
    nstop = len(nxt)
    for k2 in KEYS:                    # k2: the "other" key of this scan
        lm = _LABEL_POS_RE[k2].search(nxt)
        if lm and lm.start() < nstop:
            nstop = lm.start()         # earliest label on the next line wins
    seg2 = nxt[:nstop]
    m = _STANDALONE_WORD_INT.search(seg2)
    if m:
        # absolute position = line start (off) + line length + 1 for the
        # newline that stdout.split("\n") removed + offset within the line
        return off + len(line) + 1 + m.start(), int(m.group())
    return None, None


def find_pairs(stdout):
    """Label->value pairing with per-line bookkeeping (the TS28 oracle).

    Returns (pairs, line_loads, positions):
      pairs      {key: value}  first value each label key claims anywhere
      line_loads list of int   per output line: how many DISTINCT values the
                               labels on that line claim (>= 2 means several
                               pairs share one line = "fused").  Distinct by
                               position: in "Modulus van die deel (AB/C): 4"
                               both keys point at the SAME 4, so the line
                               still carries one pair.
      positions  {key: pos}    first occurrence of each label key (order
                               checks, e.g. TS27)

    Parameters: stdout - the program's captured stdout (str).
    Returns: tuple of (dict, list, dict) - see above.

    Worked example (checked against the real helper):
        stdout = "Voer 3 getalle in:\\nDie som is: 15\\nDie produk: 24\\n"
                 "Die deel antwoord: 4\\nDie modulus: 4\\nDie gemiddeld: 5\\n"
        pairs      = {"som": 15, "produk": 24, "deel": 4, "mod": 4, "gem": 5}
        line_loads = [0, 1, 1, 1, 1, 1, 0]
                     # one entry per split("\n") piece: the 6 printed lines
                     # plus the empty string AFTER the final newline
        positions  = {"som": 23, "produk": 38, "deel": 53, "mod": 74,
                      "gem": 89}   # byte offsets into stdout (TS27 reads
                                   # these to check the documented order)
    Fused layout, one line, no separators:
        stdout = "Som15 Produk24 Deel antwoord4 Modulus41940 "
                 "Gemiddeld64227\\n"
        pairs      = {"som": 15, "produk": 24, "deel": 4, "mod": 41940,
                      "gem": 64227}   # V8's 32-bit values survive intact
        line_loads = [5, 0]           # 5 pairs on one line = fused
    """
    # Each dict/list at its definition, with its C++ type:
    pairs = {}       # std::map<std::string, int>: key -> first claimed value
    positions = {}   # std::map<std::string, int>: key -> absolute offset
    loads = []       # std::vector<int>: one load count per output line
    # split("\n") breaks the text at every newline and DROPS the newline
    # characters; because stdout usually ends with "\n", the list has one
    # extra empty string at the end (hence the trailing 0 in line_loads).
    lines = stdout.split("\n")
    off = 0          # absolute offset of the current line's first character
    # enumerate(xs) yields (index, element) pairs so the loop knows WHERE it
    # is: C++ `for (size_t idx = 0; idx < lines.size(); ++idx)`.
    for idx, line in enumerate(lines):
        hits = []    # std::vector<std::tuple<int,int,std::string>>: every
                     # label occurrence on this line as (start, end, key)
        # finditer = std::sregex_iterator: walks ALL matches, not just the
        # first; each m yields a match object (m.start()/m.end() = offsets).
        for k in KEYS:
            for m in _LABEL_POS_RE[k].finditer(line):
                hits.append((m.start(), m.end(), k))   # append = push_back
        hits.sort()                      # left-to-right on this line
        # .sort() sorts IN PLACE (std::sort); sorted(xs) would return a new
        # list and leave the original untouched.  Tuples compare element by
        # element, so sorting by (start, end, key) orders by start offset.
        # Ternary for the next line: lines[idx+1] when it exists, else None.
        nxt = lines[idx + 1] if idx + 1 < len(lines) else None
        claimed = []                     # abs positions already claimed here
        load = 0                         # distinct values claimed on this line
        for i, (s, e, k) in enumerate(hits):
            # `if k not in positions` = map lookup miss (count == 0): record
            # the FIRST occurrence of each label only - later repeats of the
            # same word must not move the position TS27 compares against.
            if k not in positions:
                positions[k] = off + s
            vpos, val = _claim(line, nxt, hits, i, off)   # tuple unpacking
            if val is None:              # None = "this label claims nothing"
                continue                 # continue = skip to the next hit
            if vpos in claimed:
                # A label further left on this line already owns this
                # number, so the current hit is descriptive text inside
                # that label ("Modulus van die deel (AB/C): 4", or the
                # verb in "... B deel C, (A*B)/C is = 2").  It pairs
                # nothing here; its own value must come from its own line.
                continue
            claimed.append(vpos)
            load += 1
            if k not in pairs:           # first claim of a key wins
                pairs[k] = val
        loads.append(load)
        off += len(line) + 1             # +1 re-adds the newline split() cut
    return pairs, loads, positions


def first_result_pos(stdout):
    """Position of the first result label (som/produk/deel/mod/gem), or -1.

    Everything before it is input-prompt territory: every prompt a program
    prints must precede the first result line.

    Parameters: stdout - the program's captured stdout (str).
    Returns: int - byte offset of the earliest label anywhere in stdout,
             or -1 when no label occurs (callers then keep the whole
             output as "prompt territory").
    """
    best = -1                # -1 = "none found yet" (an offset is >= 0)
    for k in KEYS:
        # search = regex_search over the WHOLE string; match object or None.
        m = _LABEL_POS_RE[k].search(stdout)
        if m and (best < 0 or m.start() < best):   # `and`/`or` = && / ||
            best = m.start()  # keep the earliest offset seen so far
    return best


def parse_results(stdout):
    """Parse student stdout into (values_in_order, pairs_dict).

    values_in_order: list of five ints in documented order when the five
    label-value pairs are found (or exactly five integers exist anywhere),
    else None.
    pairs_dict: whatever label->value pairs could be found (may be partial).

    Parameters: stdout - the program's captured stdout (str).
    Returns: tuple (list|None, dict) - e.g.
        parse_results("15 24 4 4 5") ->
            ([15, 24, 4, 4, 5], {"som": 15, "produk": 24, ...});
        parse_results("Die som is: 15") -> (None, {"som": 15}).
    """
    # Tuple unpacking with the "_" throwaway name: Python's convention for
    # "ignore this element" (there is no structured binding you simply do
    # not use; here it drops line_loads and positions).
    pairs, _, _ = find_pairs(stdout)
    # all(...) = "every element true" (short-circuiting, like a loop of
    # &&); `k in pairs` on a dict tests the KEYS (map::count != 0).
    # len(pairs) == 5 is .size(): no extra keys may be present either.
    if all(k in pairs for k in KEYS) and len(pairs) == 5:
        # Every value is known BY ITS LABEL, so return them in documented
        # order (som, produk, deel, mod, gem) whatever order the student
        # printed them in.  Printing order is TS27's business (structure),
        # not a value test's.
        return [pairs[k] for k in KEYS], pairs
    # Fallback: exactly five integers in the whole output -> positional
    # findall returns a LIST of every match's text (m.group(0) each time);
    # int() converts each string to int (no overflow: arbitrary precision).
    nums = [int(x) for x in _INT_RE.findall(stdout)]
    if len(nums) == 5:
        # zip(KEYS, nums) walks the two lists in parallel and yields pairs
        # ("som",15), ("produk",24), ... (like a loop with one index over
        # both); dict(...) turns those pairs into the label->value map.
        return nums, dict(zip(KEYS, nums))
    # Neither route worked: values unknown, but the partial pairs are still
    # useful to the caller (None = "no ordered value list available").
    return None, pairs


def parsed_int_count(stdout):
    """Number of integers appearing anywhere in stdout.

    Parameters: stdout - the program's captured stdout (str).
    Returns: int - how many signed integers occur (their count, not their
             sum); "a 1 b 22 c -3" gives 3.
    """
    # findall = list of matches; len = .size().  Signed, so "-3" counts as
    # one integer, and "41940" as exactly one (greedy digit run).
    return len(_INT_RE.findall(stdout))


# (?<!\d)   lookbehind: not preceded by a DIGIT (unlike _STANDALONE_WORD_INT
#           above, letters and underscore are allowed here: "x4" still has a
#           standalone 4 - only digits fuse numbers together)
# -?\d+     the signed number
# (?!\d)    lookahead: not followed by a digit either, so "244" is one
#           token "244" and never contains the token "24"
_STANDALONE_INT = re.compile(r"(?<!\d)-?\d+(?!\d)")


def present_values(stdout, expected):
    """True when every expected value appears as a standalone integer token.

    Fallback evidence for outputs whose labels/format defeat parse_results
    (fused values like '244' do NOT match '24').

    Parameters: stdout   - the program's captured stdout (str).
                expected - list/tuple of the numbers that must appear.
    Returns: bool - True when each expected number occurs as its own token.
             Example: present_values("result 244", [24]) is False.
    """
    # List comprehension with filter (element first, then loop): the int
    # value of every standalone number in the output.
    nums = [int(x) for x in _STANDALONE_INT.findall(stdout)]
    # all() over a generator expression `(e in nums for e in expected)`:
    # `in` on a LIST is a linear search (std::find != end()), and all()
    # stops at the first miss - "is every expected value in the output?".
    return all(e in nums for e in expected)


def match(stdout, expected):
    """Evidence grade of `expected` (list in KEYS order) in stdout:
    'exact'   - parsed values equal expected in order,
    'present' - all expected values appear as standalone tokens
                (labels/order not verifiable -> R6's domain),
    'none'    - not enough evidence.

    Parameters: stdout   - the program's captured stdout (str).
                expected - the five expected values, in KEYS order.
    Returns: str - one of the three grade words (the suite's vocabulary).
    """
    vals, _ = parse_results(stdout)
    # list(expected) copies to a proper list (in case the caller passed a
    # tuple); == on lists compares element by element, order included.
    if vals == list(expected):
        return "exact"
    if present_values(stdout, expected):
        return "present"
    return "none"


def matched(m):
    """A match (exact or present) counts as evidence.

    Parameters: m - an evidence grade from match() / match_key() /
             match_keys() (str).
    Returns: bool - True for "exact" or "present", False for "none".
    """
    # `in` on a TUPLE tests membership ("m equals one of these"); the tuple
    # is a tiny fixed set, like a switch over two string constants.
    return m in ("exact", "present")


# ---------------------------------------------------------------------------
# Label-anchored value matching (the D4 oracle fix)
# ---------------------------------------------------------------------------
# WHY THIS EXISTS (read before changing):
# match() grades a *list of expected values* against the whole stdout.  When
# the list is short (e.g. [4, 4] for Deel+Modulus) the "present" fallback can
# be satisfied by ONE printed "4" (all() only needs the value once), and a
# single expected value (e.g. average 5) can be found inside a DIFFERENT
# label's value ("Deel antwoord: 5").  Both are phantom passes: the wrong
# criterion gets credit it did not earn.
#
# match_key() instead anchors the comparison on the label that owns the
# value, in four tiers:
#   tier 1  the label is paired with a value (label:value found on one line)
#           -> compare that value; wrong value = none (no rescue by other
#              labels, no presence fallback)
#   tier 2  no labels at all work, but stdout holds EXACTLY five integers
#           -> compare at the documented position (order = KEYS order)
#   tier 3  the label exists but its value could not be paired on one line
#           -> look for the first integer shortly after the label (stops at
#              the next label so we never borrow the following value)
#   tier 4  the label does not appear anywhere -> the output is unlabelled;
#           fall back to "the expected number exists as a standalone token"
#           (keeps format-varied but honest outputs working)
# Anything else (label present, value unattributable, value wrong) = none.

# Label-anchored searches use (?<![A-Za-z]) instead of \b at the start:
# in fused output ("...15Produk: 24...") the label is glued to the previous
# VALUE, and \b treats digits as word characters, so \b before "Produk"
# would never match.  Requiring only "not preceded by a letter" still
# ignores matches inside real words while accepting glued labels.
# Tokens: (?<![A-Za-z]) negative lookbehind, zero-width - assert the char
# to the left is not A-Za-z ('1' in "...15Produk" passes, the 'e' in
# "gedeel" does not); %s is %-formatting, substituting the label word;
# re.IGNORECASE = std::regex::icase.
# C++: std::map<std::string, std::regex> built with a loop would be the
# longhand of this DICT COMPREHENSION: `{k: value for k in KEYS}` builds the
# whole map in one expression (the key: value pair comes first, then the
# loop - same shape as a list comprehension, but with a colon).
_LABEL_POS_RE = {k: re.compile(r"(?<![A-Za-z])%s" % k, re.IGNORECASE)
                 for k in KEYS}


def _label_value_relaxed(stdout, key, window=60):
    """Value following `key`'s label when they are not paired on one line.

    Returns an int, or None when no integer follows within `window`
    characters (crossing at most one newline).  The search stops at the next
    result label so a missing value is never borrowed from the next line's
    label ("Gemiddeld:" ... "Produk: 24" must NOT read gem=24).

    Parameters: stdout - the program's captured stdout (str).
                key    - one of KEYS, e.g. "gem".
                window - how many characters after the label to look (int;
                         60 by default, a DEFAULT-PARAMETER VALUE like
                         timeout= in run_program).
    Returns: int | None - the first plausible value, or None ("not found").
    """
    # search over the whole stdout: the FIRST occurrence of the label wins.
    m = _LABEL_POS_RE[key].search(stdout)
    if not m:
        # `not m` is True for None (a match object is always truthy), so
        # this means "the label does not appear at all" - the caller's
        # tier-4 signal.  C++: if (!m) with an optional/regex_search.
        return None
    # Slice of `window` characters starting JUST PAST the label
    # (m.end() = one past the last label character, like m[0].second):
    # substr(m.end(), window), bounded automatically at the string's end.
    chunk = stdout[m.end():m.end() + window]
    # cut the chunk at the next result label, whichever comes first
    stop = len(chunk)
    for other in KEYS:              # `other` = each candidate neighbour key
        om = _LABEL_POS_RE[other].search(chunk)
        if om and om.start() < stop:
            stop = om.start()       # keep the NEAREST label as the boundary
    seg = chunk[:stop]
    # A fresh (uncompiled) re.search - fine on this cold path: the pattern
    # (?<![\w])-?\d+ = a number not glued to a word character on its left.
    im = re.search(r"(?<![\w])-?\d+", seg)   # (?<![\w]) = not glued to letters
    if not im:
        return None
    # count("\n") = how many newlines precede the number: at most one line
    # break may stand between the label and its value ("value too far from
    # its label" would mean it belongs to something else).
    if seg[:im.start()].count("\n") > 1:      # value too far from its label
        return None
    return int(im.group())          # group() = whole match, parsed to int


def match_key(stdout, key, expected):
    """Evidence grade of ONE labelled result (see the tier notes above).

    Returns 'exact' | 'present' | 'none' — same vocabulary as match(), so
    callers keep using matched().

    Parameters: stdout   - the program's captured stdout (str).
                key      - which result to grade, one of KEYS ("som", ...).
                expected - the correct value for that key (int).
    Returns: str - 'exact' (right value, proven by its own label/position),
             'present' (weaker evidence: value found but no label to pin
             it down), or 'none' (wrong or unattributable).
    """
    vals, pairs = parse_results(stdout)
    # tier 1: label-anchored — the authoritative answer when available
    if key in pairs:
        # Ternary: "exact" when the paired value equals the expected one,
        # otherwise 'none' - no rescue by a different label's value.
        return "exact" if pairs[key] == expected else "none"
    # tier 2: exactly five integers in the output -> positional evidence
    if vals is not None and len(vals) == len(KEYS):
        # KEYS.index(key) = the label's position in the documented order
        # (std::find(key) - KEYS.begin()): gem sits at index 4, so the
        # fifth integer is compared against the expected average.
        return "exact" if vals[KEYS.index(key)] == expected else "none"
    # tier 3: label present, value just below/next to it
    near = _label_value_relaxed(stdout, key)
    if near is not None:
        return "exact" if near == expected else "none"
    # tier 4: no label for this key anywhere -> unlabelled fallback
    if not _LABEL_POS_RE[key].search(stdout):
        return "present" if present_values(stdout, [expected]) else "none"
    # label present but its value cannot be attributed -> no evidence
    return "none"


def match_keys(stdout, expects):
    """Evidence grade for SEVERAL labelled results at once.

    expects: dict {key: expected_value} (e.g. {"deel": 4, "mod": 4}).
    'exact'   - every key matched via its own label/position,
    'present' - every key matched but at least one only weakly,
    'none'    - at least one key failed (one wrong value fails the set).

    Parameters: stdout  - the program's captured stdout (str).
                expects - map of key -> expected value for this run.
    Returns: str - the weakest of the per-key grades, promoted to 'exact'
             only when every key is 'exact'.
    """
    grades = {}              # std::map<std::string, std::string>: key -> grade
    for key, exp in expects.items():          # ordinary loop, not a comprehension
        # .items() yields (key, value) pairs, so the for header unpacks two
        # names at once: C++ `for (auto& [key, exp] : expects)`.
        grades[key] = match_key(stdout, key, exp)
    # any(...) = "exists at least one" (short-circuits on the first hit);
    # all(...) = "every element satisfies".  Both take a generator
    # expression `(expr for ...)` - a lazy sequence of bools, the Python
    # counterpart of std::any_of / std::all_of with a lambda.
    if any(g == "none" for g in grades.values()):
        return "none"
    if all(g == "exact" for g in grades.values()):
        return "exact"
    return "present"


def values_match(stdout, expected, keys=None):
    """True when parse yields values equal to expected (list in KEYS order).

    Parameters: stdout   - the program's captured stdout (str).
                expected - the five expected values, in KEYS order.
                keys     - IGNORED: nothing in the body reads it; the
                           comparison always runs in KEYS order.
    Returns: bool - False as soon as parse_results() finds no value list.
    """
    vals, _ = parse_results(stdout)
    if vals is None:          # None check with `is`: nullptr comparison
        return False
    return vals == list(expected)   # element-wise list equality


def code_only(src):
    """Strip ;-comments from assembler source (rough: semicolons in strings
    are not expected in student code).

    Parameters: src - the whole prog.asm text (str).
    Returns: str - the same text with every ";" to end-of-line removed.
    """
    # re.sub = std::regex_replace: replace EVERY match with "" (delete).
    #   ;        a literal semicolon (the x86 comment marker)
    #   [^\n]*   zero or more characters that are NOT a newline
    #            ([^\n] = negated character class: anything but line end),
    #            so each comment is erased but the line itself survives.
    # Comments must go first: a "mov eax, 1" inside a comment must not be
    # mistaken for real code by the static analysers below.
    return re.sub(r";[^\n]*", "", src)


def read_source(subdir):
    """Read the student's prog.asm as one string.

    Purpose: hand the raw source to the static analysers (ts_static.py,
             input_capture_report).
    Parameters: subdir - directory that contains prog.asm (str).
    Returns: str - the whole file content.  Raises OSError when the file
             is missing or unreadable; callers catch it (see the
             try/except in ts_r1_input._captures) and treat it as
             "no source -> no static evidence".
    """
    # os.path.join assembles the path; abspath() makes it absolute so the
    # file is found no matter where the script was started from.
    path = os.path.join(os.path.abspath(subdir), "prog.asm")
    # with open(...) as f: is RAII - the file handle closes itself when the
    # block ends, even if an exception unwinds (cf. std::ifstream with a
    # scope guard).  encoding="utf-8" decodes the bytes; errors="replace"
    # substitutes U+FFFD for undecodable bytes instead of raising, so a
    # student file saved in Latin-1 cannot crash the marker.
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()        # read() with no argument = whole file at once


# ---------------------------------------------------------------------------
# Static analysis of input handling (TS12/TS13)
# ---------------------------------------------------------------------------
# The rubric question is: after EACH InputInt/InputUInt, is the value that
# the macro left in eax taken somewhere safe (memory or another register),
# and is the FULL 32-bit value stored (not just al/ax)?  This is answered by
# reading prog.asm — no result value is involved, so R4/R5 formula errors
# cannot leak into R1 (that was the cascade bug this replaced).

# The input macro calls themselves (same spelling rule as ts_static TS05).
# Tokens: \b = word boundary on both sides, so the WHOLE word must be
# InputInt or InputUInt ("InputInt2" or "myInputInt" do not count);
# ( ... ) = capturing group 1, so m.group(1) tells WHICH macro was called.
# The caller walks it with finditer (one match object per call, in source
# order); note these are the suite's own input MACROS, not OS system calls.
_INPUT_CALL_RE = re.compile(r"\b(InputInt|InputUInt)\b")

# An instruction that OVERWRITES eax ends the "capture window": any capture
# has to happen before the input value in eax is destroyed.  Written as an
# alternation of instruction heads (the top-level | separates the SIX
# branches - alternation binds loosest, so a match may start at any of them):
#   * two-operand forms whose destination is eax   -> mov eax, ... / add eax, ...
#   * forms that always write eax (quotient/product) -> idiv / div / mul
#   * imul WITH eax as destination          -> imul eax, ebx / imul eax, ebx, 3
#   * imul with NO comma (one-operand form) -> imul ebx   (edx:eax = eax*ebx)
#   * pop eax
# The imul case is split on purpose: `imul ebx, eax` READS eax (eax keeps its
# value) and must NOT close the window, while `mul`/`idiv`/`div` always use
# eax implicitly and `imul eax, ...` / one-operand `imul` really do destroy
# it.  C++: this distinction is visible in the operand list; in a regex it
# has to be spelled out.
# Notes for readers new to regex: \b = word boundary (so "idiv" does not
# match \bdiv\b inside it, and "div" in a comment is already gone because
# code_only() stripped comments first).  The lookahead (?![^,\n]*,) is a
# NEGATIVE lookahead: it fails when a comma follows on the same line, i.e.
# "this imul has operands" - so the branch matches only the one-operand
# form.  [^,\n] = "any character except comma and newline" (\n inside a
# character class means a literal newline, which also stops a statement
# that wraps to the next line from being mistaken for a two-operand form).
# More tokens: (?:...) is a NON-capturing group - it groups the mnemonic
# lists without creating a group number (only group(1) would matter here
# and the caller never reads one); \s+ = one or more whitespace (tabs are
# fine between mnemonic and operands); the bare "," is a literal comma;
# re.IGNORECASE = std::regex::icase.
# Usage: _EAX_CLOBBER_RE.search(seg) = std::regex_search - the position of
# the FIRST clobber, which is where the window is cut.
_EAX_CLOBBER_RE = re.compile(
    r"\b(?:mov|movzx|movsx|add|sub|adc|sbb|and|or|xor|shl|shr|sal|sar|"
    r"rol|ror|lea)\s+eax\s*,"
    r"|\b(?:neg|not|inc|dec)\s+eax\b"
    r"|\b(?:mul|idiv|div)\b"
    r"|\bimul\s+eax\s*,"
    r"|\bimul\b(?![^,\n]*,)"
    r"|\bpop\s+eax\b",
    re.IGNORECASE)

# A "capture": the input value in eax is taken somewhere safe, by ANY of
# three instruction families (three alternatives of ONE regex):
#   1. mov <dest>, eax|ax|al   - a plain copy
#   2. push eax|ax|al          - saved on the stack
#   3. add/sub/adc/sbb/and/or/xor <dest>, eax  - consumed into memory or
#      another register (the classic running total: add [som], eax or
#      add ebx, eax).  The information about eax survives in <dest>, so
#      the input is not lost and the rubric's intent (06 R1d) is met.
#   * dest may carry an operand-size prefix: mov dword [a], eax
#   * dest may be memory: [a], [vals+4]
#   * dest may be a register: mov ebx, eax
# The SOURCE must be eax (or a part of it) - mov eax, [x] is a load, not a
# capture, and correctly does not match.  Note the deliberate exclusions:
#   * mul / imul / idiv / div are NOT captures (a product or quotient is a
#     DERIVED value, not the input itself - and their window-closing role
#     is handled by _EAX_CLOBBER_RE);
#   * xchg eax, <reg> is not a capture (documented limitation, below).
# Tokens: (?P<name>...) is a NAMED capturing group - read it back with
# cm.group("dest") instead of a group number (like naming a std::sub_match).
# Python rejects a repeated group name ("redefinition of group name"), so
# the third branch uses its OWN name adest instead of reusing dest, even
# though it plays the same role; C++ has no such restriction (a struct with
# one field would serve all three).
# (?:byte|word|dword)\s+ = an OPTIONAL operand-size prefix followed by
# whitespace; \[[^\]]+\] = a memory operand: literal "[", then any
# characters EXCEPT "]" ([^\]] = negated class), then "]"; [A-Za-z]\w* = an
# identifier starting with a letter (register or variable name); \s*,\s* =
# a comma with optional spaces around it (nasm accepts both "mov ebx,eax"
# and "mov ebx, eax"); the \b after eax|ax|al stops "eax2" from matching.
# The third branch ends in a LITERAL ", eax" (no group): its source is
# always the full 32-bit eax, which is why the caller records width "32"
# for it without a lookup.  In a mov match group("psrc") and group("adest")
# are None; in a push match group("src") and group("adest") are None; in an
# arithmetic match group("src") and group("psrc") are None.
_CAPTURE_RE = re.compile(
    r"\bmov\s+(?P<dest>(?:(?:byte|word|dword)\s+)?(?:\[[^\]]+\]|[A-Za-z]\w*))"
    r"\s*,\s*(?P<src>eax|ax|al)\b"
    r"|\bpush\s+(?P<psrc>eax|ax|al)\b"
    r"|\b(?:add|sub|adc|sbb|and|or|xor)\s+"
    r"(?P<adest>(?:(?:byte|word|dword)\s+)?(?:\[[^\]]+\]|[A-Za-z]\w*))"
    r"\s*,\s*eax\b",
    re.IGNORECASE)

# C++: const std::map<std::string, std::string> _CAPTURE_WIDTH = {...};
# Register name -> the WIDTH of the stored value as a string: a 32-bit
# register holds the full input, al/ax only 8/16 bits (partial stores are
# what TS13 penalises).  .get(key, "?") = map lookup with a fallback value
# instead of an exception when the key is absent.
_CAPTURE_WIDTH = {"eax": "32", "ax": "16", "al": "8"}


def input_capture_report(src):
    """Analyse eax capture after every input call in prog.asm.

    Returns a list with one dict per input call, in source order:
        {"call": "InputInt", "capture": bool, "widths": ["32", ...]}
    "capture" is True when the value in eax is taken somewhere safe - by a
    mov, a push, or an arithmetic consumption (add/sub/... <dest>, eax) -
    before eax is clobbered or the next input call arrives.  "widths"
    records the value size of each capture found in that window
    ("32"/"16"/"8"; an arithmetic capture is always "32").

    It looks for the InputInt/InputUInt macro CALLS (the suite's own input
    macros, not OS system calls) and then for instructions whose SOURCE is
    one of the registers eax, ax or al - i.e. the value the macro left
    behind being copied to memory, to another register, or folded into a
    running total.

    Known, accepted limitations (documented in 08.AI_test_generation.md):
      * OutputStr between InputInt and the store clobbers eax at run time,
        but the macro body is not in prog.asm, so static analysis cannot see
        it — the dynamic tests (TS11) cover that case;
      * xchg eax, <reg> is not counted as a capture (neither is it a
        clobber, so a later mov/push in the same window still counts);
      * mul / imul / div results are not captures - they are derived values,
        not the input itself.

    Parameters: src - the whole prog.asm text (str).
    Returns: list of dict - one per input call in source order.  For this
    source:
        call InputInt
        mov [a], eax          ; 32-bit store: capture
        call InputInt
        mov al, bl            ; eax never stored: no capture
        call InputInt
        push eax              ; captured on the stack
        call InputInt
        add [som], eax        ; folded into a running total: capture
    the report is:
        [{"call": "InputInt", "capture": True,  "widths": ["32"]},
         {"call": "InputInt", "capture": False, "widths": []},
         {"call": "InputInt", "capture": True,  "widths": ["32"]},
         {"call": "InputInt", "capture": True,  "widths": ["32"]}]
    """
    code = code_only(src)     # comments first: a "; mov eax, 1" must not
                              # be mistaken for real code below
    # finditer returns an ITERATOR (std::sregex_iterator); list() converts
    # it to a list so the code below can index it and peek at calls[i+1].
    calls = list(_INPUT_CALL_RE.finditer(code))   # list() so we can index
    report = []               # std::vector<dict>: the result, one entry
                              # appended per call below
    for i, m in enumerate(calls):
        # text between this call and the next input call (or end of file)
        seg_start = m.end()
        # Ternary picks the end of this call's window: start of the NEXT
        # call, or the end of the file for the last one (len = .size()).
        seg_end = calls[i + 1].start() if i + 1 < len(calls) else len(code)
        seg = code[seg_start:seg_end]
        # close the window at the first instruction that destroys eax
        cut = _EAX_CLOBBER_RE.search(seg)      # match object or None
        # Slicing to the cut (or keeping the whole segment when cut is
        # None) = the capture window this call is judged on.
        window = seg[:cut.start()] if cut else seg
        widths = []          # std::vector<std::string>: "32"/"16"/"8" per
                             # capture found inside the window
        for cm in _CAPTURE_RE.finditer(window):
            # Which of the three branches matched?  Only the groups of the
            # matching branch are set, the others are None (see the note on
            # _CAPTURE_RE).  `or` picks the one that matched - None is
            # falsy, so this reads "psrc if set, else src".
            if cm.group("adest") is not None:
                # Branch 3, arithmetic consumption: add <dest>, eax.  A
                # dword operation is the ONLY size nasm accepts with eax as
                # the source (`add word [x], eax` is an operand-size
                # mismatch, `add [x], eax` on a db is "operation size not
                # specified"), so a program that reaches this line has
                # stored the full 32 bits.  C++: widths.push_back("32");
                widths.append("32")
                continue
            tok = cm.group("psrc") or cm.group("src")
            # .get(key, default) = map lookup with a fallback ("?" if the
            # token were somehow not in the table); .lower() normalises
            # case because nasm mnemonics may be written MOV / Mov.
            widths.append(_CAPTURE_WIDTH.get(tok.lower(), "?"))
        # bool(list) = "is the list non-empty?": at least one capture in
        # the window -> capture True (C++: !widths.empty()).
        # m.group(1) = the macro name captured by _INPUT_CALL_RE.
        report.append({"call": m.group(1), "capture": bool(widths),
                       "widths": widths})
    return report


# ---------------------------------------------------------------------------
# Result emission (the harness contract)
# ---------------------------------------------------------------------------
def row(ts, sub_item, awarded, max_marks, status, detail, **extra):
    """Build one result row - the unit the whole harness aggregates.

    Purpose: the single constructor for test results; every family script
             builds its return value as a list of these dicts.
    Parameters: ts        - test id, e.g. "TS14" (str).
                sub_item  - rubric item code, e.g. "R2a" (str).
                awarded   - marks earned for this test (number).
                max_marks - marks available (number; 0 = nothing at stake,
                            i.e. a defence/flag/skip row).
                status    - "pass" | "partial" | "fail" for marked tests,
                            "flag" (observation, no marks), "skip" (defence
                            that could not run), "not_run" (build failed).
                detail    - human-readable explanation (str).
                **extra   - KEYWORD VARARGS: any further keyword arguments
                            (missing=[...], order=[...], ...) arrive here
                            as a dict of their own.
    Returns: dict - {"ts", "sub_item", "awarded", "max", "status", "detail"}
             plus every **extra key.  This dict IS the JSON row the README
             documents.
    """
    # A dict literal = the "row" struct.  C++ would need a struct type with
    # six named fields; here the field names are strings and the harness
    # reads them by name (r["awarded"]), so adding **extra fields later
    # needs no type change.
    r = {
        "ts": ts,
        "sub_item": sub_item,
        # float(...) converts to a float on purpose: marks are summed and
        # printed as JSON numbers (2 -> 2.0), so 1 + 1 never renders as a
        # mix of "2" and "2.0" in the report.
        "awarded": float(awarded),
        "max": float(max_marks),
        "status": status,       # pass | partial | fail | flag | not_run
        "detail": detail,
    }
    # **extra unpacks the keyword-argument dict into .update(), which copies
    # its keys into r (overwriting an existing key of the same name) -
    # like inserting a range of pairs into a std::map.
    r.update(extra)
    return r


def subtotals(rows):
    """Sum awarded/max per sub_item over rows that carry marks (max > 0).

    Parameters: rows - list of row dicts (see row()).
    Returns: dict - {sub_item: {"awarded": float, "max": float}}, e.g.
             {"R2a": {"awarded": 4.0, "max": 4.0}}.  Rows with max == 0
             (defences, flags, skips) are ignored, so they can never move
             a rubric item's total.
    """
    out = {}       # std::map<std::string, struct{double awarded, max}>:
                   # rubric item -> running sums, created on first sight
    for r in rows:
        if r["max"] <= 0:
            continue       # continue = skip this row, go to the next one
        # setdefault(key, default) = "insert if absent, then return the
        # slot": the first "R2a" row creates the zeroed struct, later rows
        # get the existing one back.  C++ map::operator[] behaves the same
        # on write; try_emplace is the closest exact match.
        s = out.setdefault(r["sub_item"], {"awarded": 0.0, "max": 0.0})
        # += on a dict entry = read, add, write back
        # (s["awarded"] = s["awarded"] + r["awarded"]).
        s["awarded"] += r["awarded"]
        s["max"] += r["max"]
    return out


def emit(script, rows, build_info=None, extra=None, argv_note=None):
    """Print the JSON result document to stdout and a human summary to stderr.

    Parameters: script      - the emitting script's file name (str).
                rows        - list of row dicts (see row()).
                build_info  - the build() result dict, or None for scripts
                              that never build (ts_static.py reads source).
                extra       - optional dict merged into the document
                              (e.g. a captured transcript), or None.
                argv_note   - optional str recorded as "argv_note".
    Returns: None - the effect IS the output: JSON on stdout (the harness
             parses it), a readable table on stderr (a human reads it).
    """
    subs = subtotals(rows)     # per-rubric-item sums (see subtotals)
    # Generator expressions `(s["awarded"] for s in subs.values())` produce
    # one value at a time, lazily, and sum() adds them - no intermediate
    # list exists (C++: std::accumulate over the map's values).
    # .values() iterates just the map's values (cf. .keys(), .items()).
    totals = {
        "awarded": sum(s["awarded"] for s in subs.values()),
        "max": sum(s["max"] for s in subs.values()),
    }
    # The document = the JSON structure shown in README "Output contract".
    doc = {
        "script": script,
        # Conditional expression (ternary) split over two lines: the build
        # info dict when build_info is truthy (a dict), JSON null (None)
        # when the caller passed nothing.
        "build": {"ok": build_info["ok"], "stage": build_info["stage"]}
        if build_info else None,
        "tests": rows,
        "subtotals": subs,
        "totals": totals,
    }
    if extra:                  # truthiness: None or {} means "nothing to add"
        doc.update(extra)      # merge the extra keys into the document
    if argv_note:
        doc["argv_note"] = argv_note   # subscript assign = insert/overwrite

    # human summary -> stderr
    # print(..., file=sys.stderr) writes to STDERR instead of stdout -
    # C++: std::cerr << ... << std::endl;  Keeping the streams apart is
    # what lets the harness parse stdout as pure JSON while a human reads
    # the summary next to it.  "%s" is the printf string conversion.
    print("== %s ==" % script, file=sys.stderr)
    if build_info and not build_info["ok"]:
        print("  BUILD FAILED at stage: %s" % build_info["stage"], file=sys.stderr)
    for r in rows:
        # printf field specifiers, exactly like C: %-5s = string left-
        # aligned in a 5-char field, %5.1f = float with one decimal right-
        # aligned in a 5-char field - the result is an aligned table.
        print("  %-5s %-7s %5.1f/%-5.1f %-8s %s"
              % (r["ts"], r["sub_item"], r["awarded"], r["max"],
                 r["status"], r["detail"]), file=sys.stderr)
    print("  TOTAL %.1f/%.1f" % (totals["awarded"], totals["max"]),
          file=sys.stderr)
    # json.dump serialises the document DIRECTLY into the stdout stream
    # (json.dumps would first build one big string).  ensure_ascii=False
    # keeps non-ASCII characters (Afrikaans text) readable instead of
    # \uXXXX escapes; indent=2 pretty-prints with two spaces per level.
    json.dump(doc, sys.stdout, ensure_ascii=False, indent=2)
    print()                    # one empty line: terminates the JSON output


def not_run_rows(script, tests_spec, reason):
    """Rows for every test in the family when the build failed.

    tests_spec: iterable of (ts_id, sub_item, max_marks) triples.

    Parameters: script     - the emitting script's name (str).  NOTE: the
                             body never reads it; callers still pass it so
                             every family calls this helper the same way.
                tests_spec - the family's test catalogue (iterable of
                             3-tuples, e.g. [("TS14", "R2a", 4), ...]).
                reason     - the detail text for every row (str), usually
                             the failing build stage.
    Returns: list of row dict - one row per test, awarded 0, status
             "not_run", so the harness still knows the family's full size.
    """
    rows = []                  # std::vector<dict>, filled one row per test
    for ts, sub_item, max_marks in tests_spec:
        # Tuple unpacking in the for header: each element is a 3-tuple
        # split into three names (C++ structured bindings).
        rows.append(row(ts, sub_item, 0, max_marks, "not_run", reason))
    return rows


def run_family(subdir, script_path, ts=None, support=None, timeout=None,
               total_timeout=300):
    """Run one family script and return its parsed JSON document.

    Returns {"name", "doc" (dict|None), "stderr" (str), "error" (str|None)}.
    This is the single code path used by both the run_all.py driver and the
    vpl_report.py harness.

    Parameters: subdir        - submission directory handed to the child as
                               its positional "submission" argument.
                script_path   - path of the family script to execute.
                ts            - optional "--ts" filter (str or None).
                support       - optional "--support" dir (str or None).
                timeout       - optional "--timeout" seconds (number/None).
                total_timeout - hard limit for the WHOLE child run, seconds
                                (default 300: a default-parameter value).
    Returns: dict - "name": script file name; "doc": the JSON document as a
             dict, or None when the child printed no usable JSON; "stderr":
             the child's human summary; "error": None on success, else why
             the child could not be run or parsed.
    """
    # A LOCAL import: subprocess is already imported at the top of this
    # module; importing it again here only rebinds the name (Python caches
    # modules in sys.modules, nothing is loaded twice).  It keeps this
    # function readable on its own.
    import subprocess
    # sys.executable = the interpreter running THIS process, so the child
    # script runs under exactly the same Python (cf. the shebang line).
    # The list is the child's argv vector: argv[0] = program, the rest are
    # its arguments; subdir becomes the child's positional argument.
    cmd = [sys.executable, script_path, subdir]
    if ts:
        cmd += ["--ts", ts]     # += on a list appends items in place
    if support:                 # (push_back of several elements - unlike
        cmd += ["--support", support]   # += on a number, which adds)
    if timeout:
        cmd += ["--timeout", str(timeout)]   # str(): argv entries are text
    name = os.path.basename(script_path)     # file name without directories
    try:
        # Run the child to completion, keeping its output out of our own
        # streams; total_timeout kills a child that hangs (raises, see
        # the except below).
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=total_timeout)
    except Exception as e:
        # C++: catch (...) - any failure (missing script, child killed by
        # the total_timeout, ...) is recorded instead of aborting the whole
        # aggregation run; str(e) carries the message.
        return {"name": name, "doc": None, "stderr": "", "error": str(e)}
    doc = None
    err = None
    try:
        # json.loads parses the child's JSON TEXT back into dicts/lists/
        # ints - the inverse of emit()'s json.dump (like json::parse).
        doc = json.loads(p.stdout)
    except (ValueError, TypeError):
        # A tuple of exception types = "catch either one": ValueError is
        # what json.loads raises on malformed text (JSONDecodeError is a
        # subclass of it); TypeError covers stdout being None.
        err = "no parseable JSON on stdout (first bytes: %r)" % \
              (p.stdout or "")[:120]
        # %r formats with repr() (quotes and escapes visible); the trailing
        # backslash continues the statement onto the next line; (p.stdout
        # or "") substitutes "" when stdout is None; [:120] keeps only the
        # first 120 characters (substr(0, 120)) so a long traceback cannot
        # flood the report.
    return {"name": name, "doc": doc, "stderr": p.stderr, "error": err}


def common_parser(description):
    """Build the command-line parser shared by every family script.

    Purpose: one place defines the options every script accepts, so all
             nine scripts behave identically.
    Parameters: description - one-line purpose shown by --help (str).
    Returns: argparse.ArgumentParser - the CALLER finishes the job with
             .parse_args(), which returns an object whose ATTRIBUTES are
             the parsed options:
                 args = vc.common_parser("...").parse_args()
                 args.submission  # str, default "." (the cwd)
                 args.support     # str or None
                 args.ts          # str or None
                 args.timeout     # float, default DEFAULT_TIMEOUT
    """
    # Local import again (see run_family).  argparse is Python's standard
    # option parser - the declarative counterpart of getopt_long: instead of
    # walking argv yourself, each add_argument() registers one option and
    # the parser validates and converts everything.
    import argparse
    ap = argparse.ArgumentParser(description=description)
    # "submission" (no dashes) is a POSITIONAL argument; nargs="?" makes
    # it OPTIONAL - when absent the value falls back to default "." (the
    # current directory, i.e. "the submission is where I am standing").
    ap.add_argument("submission", nargs="?", default=".",
                    help="directory containing prog.asm (default: cwd)")
    ap.add_argument("--support", default=None,
                    help="directory with IO.inc / IO32Linux.asm "
                         "(default: ../nasm_supporting_files or "
                         "$DA1_SUPPORT_DIR)")
    # --ts: run only these test ids (comma-separated); None = run them all.
    ap.add_argument("--ts", default=None,
                    help="run only the test(s) with this TS id, e.g. TS14")
    # type=float converts the option's TEXT to a float before storing it
    # (a non-numeric value makes the parser exit with an error); the
    # default is the module constant DEFAULT_TIMEOUT.
    ap.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    return ap


def filter_rows(rows, only_ts):
    """Keep only the rows whose test id is listed in --ts.

    Parameters: rows    - list of row dicts (see row()).
                only_ts - the raw --ts value: "TS14,TS15", or None/"" when
                          no filter was requested.
    Returns: list of row dicts - the matching rows; the ORIGINAL list
             object is returned untouched when no filter applies.
    """
    # Truthiness: None (flag absent) and "" (empty string) are both false,
    # so this reads "no --ts given" -> keep everything.
    # C++ with std::optional<std::string>:
    #     if (!only_ts || only_ts->empty()) return rows;
    if not only_ts:
        return rows
    # Set comprehension {expr for x in xs}: build a std::set in one line.
    # only_ts.split(",") cuts the option at every comma into a list of
    # substrings ("TS14, TS15" -> ["TS14", " TS15"]); .strip() trims the
    # spaces, .upper() normalises case so "ts14" still matches; the { }
    # removes duplicates.  `in` on a set is a hash lookup (O(1)).
    wanted = {t.strip().upper() for t in only_ts.split(",")}
    # List comprehension WITH a filter (element first, then loop, then
    # condition): one row per row whose id is in `wanted`.
    # C++: std::copy_if(rows.begin(), rows.end(), std::back_inserter(out),
    #                   [&](auto& r){ return wanted.count(r["ts"]); });
    return [r for r in rows if r["ts"].upper() in wanted]
