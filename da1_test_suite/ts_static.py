#!/usr/bin/env python3
# "Shebang": only used when this file is EXECUTED directly (./ts_static.py);
# it must stay on line 1, so no comment may be written above it.  The suite
# runs it with `python3 file.py`, where the shebang is ignored.
"""T3 static structural tests: TS02–TS07 (rubric S1d–f, R1a + H1a/H1b flags).

Inspects prog.asm WITHOUT executing it. TS06/TS07 carry no automated marks —
they produce flag lists that feed the human checklist items H1a and H1b.
"""

# C++: `import re` loads the regex module (std::regex), `import sys` the
# interpreter module (sys.exit); `import vpl_common as vc` is a NAMESPACE
# ALIAS (`namespace vc = vpl_common;`) for the shared helpers.
import re
import sys

import vpl_common as vc


def _has(src, *words):
    # NOTE: dead code — nothing in this file (or anywhere else in the suite)
    # calls _has(); every test below builds its own regexes.  Kept as-is.
    # `*words` is a VARIADIC parameter (C++: parameter pack / std::initializer_list):
    # the caller may pass any number of strings, which arrive as a tuple.
    # `w in src for w in words` is a GENERATOR EXPRESSION — a lazy loop that
    # yields one boolean at a time instead of building a list (C++: a range
    # over words), and `all(...)` is true only when every yielded value is
    # truthy (C++: std::all_of), i.e. every word occurs in src.
    return all(w in src for w in words)


def ts02(src):
    """Framework directives present (S1d).

    Parameters:
      src: the whole text of the student's prog.asm (str).

    Returns:
      dict — one result row (max 1); extra key `checks` maps each of the
             four directives to True/False.
    """
    # A dict literal (C++: std::map<std::string,bool>) keyed by a readable
    # directive name whose value is whether the source satisfies it; the
    # names are what the detail message prints when something is missing.
    checks = {
        # %include\s+["\']IO\.inc["\']  — re.search finds it anywhere:
        #   %include    the directive as written in the source
        #   \s+         one or more whitespace chars (\s = space/tab/newline)
        #   ["\']       ONE quote character, either " or ' (a character class)
        #   IO\.inc     the name with an ESCAPED dot (\. matches a literal
        #               dot only; unescaped "." would match any character)
        #   ["\']       the closing quote (need not be the same kind)
        # bool(...) turns the match object (or None) into a real True/False.
        '%include "IO.inc"': bool(re.search(r'%include\s+["\']IO\.inc["\']', src)),
        # re.IGNORECASE = std::regex::icase, so "bits 32" and "BITS 32" both hit.
        "BITS 32": bool(re.search(r'BITS\s+32', src, re.IGNORECASE)),
        # re.MULTILINE (re.M) makes ^ match at the START OF EVERY LINE, not
        # only at the start of the string, so this finds indented section
        # directives too.  re.findall returns a LIST of the matches (no
        # capturing group -> the whole matches), so len() counts them;
        # \. = literal dot, \w+ = one or more word characters ([A-Za-z0-9_]).
        "three sections": len(re.findall(r'^\s*section\s+\.\w+', src, re.M)) >= 3,
        # the entry point, same ^ ... re.M rule; \s+ allows "global _start"
        # to be indented or "global   _start".
        "global _start": bool(re.search(r'^\s*global\s+_start', src, re.M)),
    }
    # List comprehension over the dict's (key, value) pairs: keep the names
    # whose value is falsy (False).  `if not v` is truthiness — False is
    # false, so not False == True and the entry survives the filter.
    missing = [k for k, v in checks.items() if not v]
    ok = not missing                 # an empty list is false -> not [] == True
    return vc.row("TS02", "S1d", 1 if ok else 0, 1, "pass" if ok else "fail",
                  "all directives present" if ok else "missing: " + ", ".join(missing),
                  checks=checks)


def ts03(src):
    """No direct system calls (S1e).

    Parameters:
      src: the whole text of the student's prog.asm.

    Returns:
      dict — one result row (max 1): pass when no syscall instruction is
             present, fail otherwise (students must use the IO macros).
    """
    # vc.code_only() strips everything from a ";" to the end of the line,
    # so a syscall mentioned in a COMMENT is not reported.
    code = vc.code_only(src)
    # `or` short-circuits like C++ ||: re.search returns a match object or
    # None, so the first pattern that matches makes the whole expression
    # truthy; bool(...) then turns it into exactly True/False.
    #   int\s+0x80   the software interrupt used for Linux i386 syscalls
    #                (\s+ = whitespace between the mnemonic and 0x80)
    #   syscall\b    the x86-64 style entry; \b = word boundary, so
    #   sysenter\b   "syscall" does not match inside a longer word
    bad = bool(re.search(r'int\s+0x80', code) or
               re.search(r'syscall\b', code) or
               re.search(r'sysenter\b', code))
    # `0 if bad else 1`: marks are INVERTED — 1 for the correct ABSENCE of
    # a syscall, 0 when one was found.
    return vc.row("TS03", "S1e", 0 if bad else 1, 1,
                  "fail" if bad else "pass",
                  "direct syscall found" if bad else "no direct syscalls")


def ts04(src):
    """Required instruction/macro families present (S1f).

    Parameters:
      src: the whole text of the student's prog.asm.

    Returns:
      dict — one result row (max 1); extra key `families` maps each family
             to True/False.
    """
    # .lower() makes every following test case-insensitive by lowering the
    # SOURCE (the patterns themselves are written in lower case).
    code = vc.code_only(src).lower()
    # Dict of family name -> bool (see ts02).  Two different membership
    # tests are mixed on purpose:
    #   "x" in code       SUBSTRING search (C++: code.find("x") != npos) —
    #                     fine for "outputint", which only occurs as the
    #                     macro name, and for "mul", which also covers imul;
    #   re.search(r'\badd\b', code)  a proper word match, because the plain
    #                     substring "add" also occurs inside "address".
    families = {
        "OutputStr": "outputstr" in code,
        "OutputInt/OutputUInt": ("outputint" in code) or ("outputuint" in code),
        "add": bool(re.search(r'\badd\b', code)),
        "mul/imul": ("mul" in code) or ("imul" in code),
        "div/idiv": ("div" in code) or ("idiv" in code),
    }
    missing = [k for k, v in families.items() if not v]
    ok = not missing
    return vc.row("TS04", "S1f", 1 if ok else 0, 1, "pass" if ok else "fail",
                  "all families present" if ok else "missing: " + ", ".join(missing),
                  families=families)


def ts05(src):
    """Exactly three InputInt calls (R1a, 2 marks).

    Parameters:
      src: the whole text of the student's prog.asm.

    Returns:
      dict — one result row (max 2); extra key `count` is how many calls
             were found.
    """
    code = vc.code_only(src)   # comments stripped, so a macro call in a
                               # comment is not counted
    # \bInputInt\b — word boundaries on both sides, so "InputInt" is not
    # counted when it is part of a longer identifier ("InputInteger").
    # re.findall returns a list of matches (no group -> whole matches),
    # so len() is the number of calls.
    n = len(re.findall(r'\bInputInt\b', code))
    if n == 3:
        awarded, status, detail = 2, "pass", "exactly three InputInt"
    else:
        # %d inserts the count found; the failure message doubles as the
        # lecturer's explanation of what was expected.
        awarded, status, detail = 0, "fail", "%d InputInt call(s), expected 3" % n
    return vc.row("TS05", "R1a", awarded, 2, status, detail, count=n)


def ts06(src):
    """Flag heuristic: numeric variables declared with intent (feeds H1a).

    Flags (cohort-calibrated):
      * any resb/resw reservation (integers need resd/dd);
      * db/dw declarations with a NUMERIC initializer other than 10
        (10 = newline constants like 'NL db 10,0' are legitimate).
    False positives are acceptable: this is a flag for the human checklist.

    Parameters:
      src: the whole text of the student's prog.asm.

    Returns:
      dict — one result row with max 0 and status "flag" (no marks, an
             observation for the human marker); extra key `flag_suspects`
             is the list of suspicious declarations found.
    """
    code = vc.code_only(src)          # comments do not count as declarations
    flags = []                        # std::vector<std::string> of findings
    # re.finditer returns an ITERATOR over match objects (C++:
    # std::sregex_iterator): one match at a time, so each can be examined
    # with .group(n) — group 1 is the FIRST capturing group, group 2 the
    # second, and so on (m[1].str() in C++).
    #   ^                 line start — only meaningful with re.M below
    #   \s*               optional leading indentation
    #   ([A-Za-z_]\w*)    group 1: the LABEL's name — an identifier that
    #                     starts with a letter or underscore, then word
    #                     characters (\w = [A-Za-z0-9_])
    #   \s+               space between name and directive
    #   (res[bw])         group 2: literally "resb" or "resw"
    #   \s+ (\w+)         space then group 3: the size (e.g. 4)
    # re.M = MULTILINE so ^ matches at every line start.
    for m in re.finditer(r'^\s*([A-Za-z_]\w*)\s+(res[bw])\s+(\w+)', code, re.M):
        flags.append("%s: %s (byte/word reservation)" % (m.group(1), m.group(2)))
    # Same shape, but the directive is "db" or "dw" and group 3 is an
    # INTEGER: -? = an optional minus sign, \d+ = one or more digits.
    for m in re.finditer(
            r'^\s*([A-Za-z_]\w*)\s+(d[bw])\s+(-?\d+)', code, re.M):
        if int(m.group(3)) != 10:  # newline constants are fine
            # int("10") converts the matched TEXT to a number, since
            # group(3) is a str and "10" != 10 would always be true.
            flags.append("%s: %s %s (numeric byte/word)"
                         % (m.group(1), m.group(2), m.group(3)))
    # status "flag" and max 0: this row can neither award nor deduct
    # marks; vpl_report.py routes it to the human checklist H1a.
    return vc.row("TS06", "H1a", 0, 0, "flag",
                  "; ".join(flags) if flags else
                  "no suspicious integer sizing detected",
                  flag_suspects=flags)


def ts07(src):
    """Flag heuristic: completeness — stubbed sections / placeholder text (feeds H1b).

    Cohort-calibrated: an *empty .bss is normal* (43/45 have one and all are
    complete programs), so only these are flagged:
      * an empty .text section (comment-only code area),
      * a missing Exit call,
      * TODO/FIXME/placeholder text.

    Parameters:
      src: the whole text of the student's prog.asm.

    Returns:
      dict — one result row with max 0 and status "flag"; extra key
             `flag_issues` lists the problems found (the human reads them).
    """
    code = vc.code_only(src)          # comments already stripped for .text
    flags = []                        # std::vector<std::string>
    # Split the file into "section header + its body" pairs.  re.finditer
    # walks every match (one per section); the pattern is one long raw
    # string r"..." (the C++ R"(...)" — no backslash is an escape):
    #   (section\s+\.\w+)         group 1: the header "section .text"
    #                             (\s+ = whitespace, \. = literal dot,
    #                             \w+ = the section name)
    #   (                          group 2: the BODY, built from
    #     (?:                      a NON-capturing group (no group number)
    #       (?!^section\s)         negative lookahead: at this position a
    #                             line must NOT start with "section "
    #                             (in C++ terms: stop if the next line is
    #                             another header), so the body never runs
    #                             past its own section
    #       [\s\S]                 any character AT ALL — [\s\S] is "whitespace
    #                             or non-whitespace", i.e. including newlines
    #                             (a plain "." would not match "\n")
    #     )*?                      ... repeated, LAZILY (*? = as few as
    #                             possible), so the body stops as early as
    #     )                         the next alternative can match
    #   (?=^section\s|\Z)          lookahead: stop right BEFORE the next
    #                             line that begins with "section "
    #                             (^ = line start thanks to re.M), or at
    #                             the END of the string (\Z, like "$"
    #                             without re.MULTILINE)
    for m in re.finditer(
            r'(section\s+\.\w+)((?:(?!^section\s)[\s\S])*?)(?=^section\s|\Z)',
            code, re.M):
        # .split() on whitespace (like C++ istringstream) -> ["section",
        # ".text"]; [1] is the second field.  group(1) is the header.
        sec = m.group(1).split()[1]
        # group(2) is the body: strip() trims surrounding whitespace, so
        # "" means "nothing but whitespace (and, here, already-removed
        # comments)".  Only .text is flagged: an empty .bss is normal.
        if m.group(2).strip() == "" and sec == ".text":
            flags.append("empty section .text (comment-only)")
    # re.search(r'\bExit\b', code): the macro must appear as a whole word —
    # \b is a word boundary, so a name like "ExitProgram" (letters follow
    # "Exit") does NOT match and does not count as an Exit call.
    if not re.search(r'\bExit\b', code):
        flags.append("no Exit call")
    # The placeholder scan runs on `src`, the RAW file: a TODO hidden in a
    # comment must still be reported, unlike the two checks above.
    #   \b ( ... ) \b   a whole word; group 1 = which alternative matched
    #                   (alternation |, parentheses group it)
    #   HIER\s+kom      the Afrikaans template text ("hier kom ...")
    #   re.I            case-insensitive (std::regex::icase)
    ph = re.search(r'\b(TODO|FIXME|PLACEHOLDER|HIER\s+kom)\b', src, re.I)
    if ph:
        # group(0) = the ENTIRE match (m[0].str() in C++), e.g. "todo".
        flags.append("placeholder text: " + ph.group(0))
    return vc.row("TS07", "H1b", 0, 0, "flag",
                  "; ".join(flags) if flags else "no stub/placeholder detected",
                  flag_issues=flags)


# The test table: TS id -> (function, rubric sub-item, maximum marks).
# C++: std::map<std::string, std::tuple<TestFn, std::string, int>>;
# TS06/TS07 have max = 0 — they are flags for the human checklist.
TESTS = {
    "TS02": (ts02, "S1d", 1),
    "TS03": (ts03, "S1e", 1),
    "TS04": (ts04, "S1f", 1),
    "TS05": (ts05, "R1a", 2),
    "TS06": (ts06, "H1a", 0),
    "TS07": (ts07, "H1b", 0),
}


def main():
    """Read prog.asm and run the six static checks over its text.

    This is the only family that does NOT build or execute anything, so it
    also works for submissions whose source cannot be assembled.

    Parameters: none (the command line comes from sys.argv).

    Returns:
      int — 1 when prog.asm could not be read, 0 otherwise.
    """
    # argparse: positional `submission` plus --support/--ts/--timeout
    # (only --ts matters here; the others are ignored by this family).
    ap = vc.common_parser("T3 static structural tests (TS02-TS07)")
    args = ap.parse_args()

    # try / except is C++ try / catch: if read_source() throws (file not
    # found, permission denied — both are OSError subclasses, C++:
    # std::filesystem::error), control jumps to the handler instead of
    # killing the script.
    try:
        src = vc.read_source(args.submission)   # the whole file as a str
    except OSError as e:
        # Every test becomes a "not_run" row: the comprehension unpacks
        # each dict value into (fn, sub, mx); `fn` is never used because
        # there is nothing to run.
        rows = [vc.row(ts, sub, 0, mx, "not_run", "cannot read prog.asm: %s" % e)
                for ts, (fn, sub, mx) in TESTS.items()]
        # build_info is faked as {"ok": False, "stage": "read"} so emit()
        # still prints a BUILD FAILED-style line naming the failing stage.
        vc.emit("ts_static.py", rows, build_info={"ok": False, "stage": "read"})
        return 1

    # List comprehension: one row per test, each test taking only `src`.
    rows = [fn(src) for fn, _, _ in TESTS.values()]
    rows = vc.filter_rows(rows, args.ts)   # honour --ts, else keep all
    # No build_info argument: the emitted document carries "build": null,
    # because this family never assembles anything.
    vc.emit("ts_static.py", rows)
    return 0                          # 0 = success exit status


if __name__ == "__main__":
    # Runs only when this file is the program started (not when imported);
    # sys.exit(status) sets the process exit code (0 = ok, 1 = failure).
    sys.exit(main())
