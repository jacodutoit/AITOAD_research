#!/usr/bin/env python3
"""DA1 VPL report generator — the aggregation layer of the auto-marker.

Runs the nine family test scripts, aggregates their per-test credit per
rubric item (06.Marking_rubric.md section 1), applies the defence-routing
and 40%-cap rules, and renders VPL evaluation output:

    Comment :=>> <feedback line>
    ...
    Grade :=>> <automated award, 0-87>

Feedback language: Afrikaans, restricted to the vocabulary of DA1.docx
and the weighting table (see feedback_af.py and 09.VPL_auto_marker_generation.md).
Every authored line is linted against the forbidden internal ids.

This script is executed by vpl_evaluate.sh while ALL activity files are
still present in the working directory (Phase A architecture: the report
computed here is embedded into vpl_execution, so no execution file needs
to survive the "files to keep" removal step).

Usage:
    python3 vpl_report.py [submission_dir] [--support DIR] [--timeout S]
"""

# ---------------------------------------------------------------------------
# READING GUIDE
# ---------------------------------------------------------------------------
# C++: `#!/usr/bin/env python3` on line 1 is a "shebang": it lets a Unix shell
#      start the file directly (./vpl_report.py) with the python3 found on PATH.
# C++: The triple-quoted text above is the module docstring: a plain string
#      that is the first statement of the file. Python stores it in
#      vpl_report.__doc__ and nothing is printed. It is documentation only.
#
# Call chain, started at the bottom of the file by main():
#     run_suite()  run the 9 family scripts -> their parsed JSON documents
#     aggregate()  merge their rows -> marks per rubric criterion (THE rules)
#     render()     build the feedback lines (Afrikaans text from feedback_af.py)
#     grade_of()   turn the award into the grade string
#     emit()       print "Comment :=>> ..." and "Grade :=>> ..." on stdout
#
# A "row" is one test result: a dict, i.e. a map keyed by strings that keeps
# insertion order. Fixed keys:
#     ts        test id, e.g. "TS14"
#     sub_item  rubric item the test belongs to, e.g. "R2a" or "H1a"
#     awarded   marks awarded (float)
#     max       marks the test is worth (float); 0 for defence/flag/skip rows
#     status    pass | partial | fail (carry marks), flag (observation for the
#               human marker), skip (defence run crashed: informational, never
#               deducts), not_run (the build failed so the test could not run)
#     detail    one-line English description for the maintainer (NOT shown)
# plus optional extras such as "log", "observed", "faulted", "probe".

# One import per module. A module is like a header + library in one: it is
# loaded once and its names are then reached as module.name.
import argparse        # command-line parsing (a ready-made getopt)
import os               # file paths, environment variables (<filesystem>, getenv)
import re               # regular expressions (<regex>), used as re.search(...)
import sys               # sys.argv, sys.exit, sys.stdout, sys.stderr
import time               # time.time(): wall-clock seconds, for the timing line

# C++: `import x as y` is a namespace alias: `namespace vc = vpl_common;`.
import vpl_common as vc    # shared helpers: run_family(), VECTORS, run_program()
import feedback_af as fa   # all student-facing Afrikaans strings and tables

# The directory holding this script, as an absolute path. `__file__` is the
# path of the current file, os.path.abspath() makes it absolute and normalises
# it, os.path.dirname() drops the file name. The family scripts are looked up
# next to this file, so the report works from any current directory.
HERE = os.path.dirname(os.path.abspath(__file__))

# C++: std::vector<std::string> SCRIPTS = {...};
# File names (without ".py") of the nine family test scripts, in run order.
SCRIPTS = ["ts_build", "ts_static", "ts_liveness", "ts_r1_input",
           "ts_r2_sum", "ts_r3_product", "ts_r4_divmod",
           "ts_r5_average", "ts_r6_output"]

# The automated part of the mark is at most 87; a human marker adds up to 13.
AUTOMATED_MAX = 87
HUMAN_MAX = 13

# Internal ids a student must never see (vocabulary contract).
# re.compile() builds the pattern ONCE into a reusable object (std::regex).
# The pattern is two adjacent raw string literals: Python joins them (as C++
# does), and the r"..." prefix keeps every backslash literal (R"(...)" in C++).
#   \b          word boundary: a zero-width test "a word character on exactly
#               one side" (no equivalent token in std::regex)
#   TS\d{2}     "TS" followed by exactly two digits (\d = [0-9])
#   [...]       one character out of the set, e.g. [1-8]
#   |           alternation: any one of the six alternatives
# Whole words TS01, M15, E06, V1..V8, T1..T8 and H1a..H6b therefore match.
_FORBIDDEN = re.compile(r"\bTS\d{2}\b|\bM\d{2}\b|\bE\d{2}\b|\bV[1-8]\b"
                        r"|\bT[1-8]\b|\bH\d[a-b]\b")

# C++: std::vector<std::string> _lint_warnings;  (a module-level global)
# Every line in which _lint() finds a forbidden id; main() reports them on stderr.
_lint_warnings = []


def _lint(text):
    """Purpose: check one feedback line for internal ids before the student
    sees it.

    Parameters: text (str) - a line about to be added to the report.
    Returns: str - the same text, unchanged. Because the text comes back
    untouched, callers simply wrap a string in _lint(...) where it is made.
    Side effect: appends the text to _lint_warnings when it has a match.
    """
    # re.search() looks for the first match anywhere in the text and returns a
    # match object, or None when there is none (std::regex_search). Truthiness:
    # a match object is true and None is false, so this is `if (m != nullptr)`.
    if _FORBIDDEN.search(text):
        _lint_warnings.append(text)      # append = push_back
    return text


# ---------------------------------------------------------------------------
# Run + aggregate
# ---------------------------------------------------------------------------
def run_suite(subdir, support=None, timeout=None):
    """Purpose: run all nine family scripts against one submission.

    Parameters: subdir (str) - directory holding the student's prog.asm.
                support (str or None) - dir with IO.inc / IO32Linux.asm
                    (None lets vpl_common support_dir() fall back to
                    $DA1_SUPPORT_DIR / ../nasm_supporting_files / cwd).
                timeout (float or None) - per-test run timeout in seconds
                    (None lets vpl_common use its 5 s default).
    Returns: list of nine dicts, one per script, each
        {"name", "doc" (parsed JSON document or None), "stderr",
         "error" (str when the script crashed, else None)}.
    """
    # C++: a list comprehension is a vector built with an initializer loop:
    #      std::vector<Doc> out;
    #      for (auto& s : SCRIPTS)
    #          out.push_back(vc.run_family(subdir, HERE + "/" + s + ".py", ...));
    # The order of SCRIPTS is the order of execution.
    return [vc.run_family(subdir, os.path.join(HERE, s + ".py"),
                          support=support, timeout=timeout)
            for s in SCRIPTS]


def aggregate(results):
    """Merge script documents into criterion scores and feedback inputs.

    Parameters: results (list) - the nine dicts returned by run_suite().
    Returns: dict with the criterion scores ("crit", keyed by "S1"/"R1".."R6",
        each {"awarded", "max"}), the capped total ("awarded"), the build
        gate ("build_ok", "build_row"), the feedback queues ("flags",
        "skips", "problems"), any family script errors ("script_errors"),
        every raw row ("rows") and a placeholder "submission".
    The four marking rules live here: build gate zeroes the automated part,
    a failed defence row zeroes the rubric item it names, a skip row never
    deducts, and the total is capped at AUTOMATED_MAX (87).
    """
    # C++: std::vector<Row> rows; std::vector<std::string> script_errors;
    rows, script_errors = [], []
    for r in results:
        if r["doc"] is None:
            # "%s: %s" % (a, b) is printf("%s: %s", a, b): %-formatting.
            script_errors.append("%s: %s" % (r["name"], r["error"]))
        else:
            # .extend() appends every element of the inner list (vector
            # insert of a whole range); .append() would nest instead.
            rows.extend(r["doc"]["tests"])

    # 1. per-rubric-item sums (rows that carry marks)
    # items: map from rubric sub-item code ("R4b") to {"awarded", "max"},
    # like std::map<std::string, std::pair<double,double>>; a dict (map)
    # keyed by a string that keeps insertion order.
    items = {}
    for row in rows:
        if row["max"] > 0:
            # setdefault(k, v) = "insert if absent, then return the slot":
            # a fresh {"awarded": 0.0, "max": 0.0} is created the first
            # time a sub-item is seen, reused afterwards.
            it = items.setdefault(row["sub_item"], {"awarded": 0.0, "max": 0.0})
            it["awarded"] += row["awarded"]
            it["max"] += row["max"]

    # 2. build gate: failure -> automated component = 0 (40% cap rule)
    # next(iterator, default): pop the first TS01 row out of the generator
    # expression (a lazy loop), or None when there is none — like finding
    # an element and testing for end(). bool() makes the two conditions a
    # single true/false: no TS01 row at all also counts as "not built".
    ts01 = next((r for r in rows if r["ts"] == "TS01"), None)
    build_ok = bool(ts01 and ts01["status"] == "pass")
    if not build_ok:
        # Zero every sub-item in place: iterating .values() yields the
        # inner dicts themselves, so assigning to it["awarded"] mutates
        # the stored objects (no copy is made).
        for it in items.values():
            it["awarded"] = 0.0
    else:
        # 3. defence routing: a failed defence zeroes its named item
        # Defence rows carry max <= 0 (they earn no marks themselves);
        # their job is to invalidate the item named in sub_item when they
        # fail. Skip rows (crashed run) never reach here: status is not
        # "fail". The multi-line condition is wrapped inside brackets —
        # Python continues the expression, there is no `&&` to write.
        for row in rows:
            if (row["ts"] in fa.DEFENCE_TESTS and row["status"] == "fail"
                    and row["max"] <= 0):
                # .get(key) is a map lookup returning None (nullptr)
                # when absent, instead of operator[] which would insert.
                it = items.get(row["sub_item"])
                if it:
                    it["awarded"] = 0.0

    # 4. criterion totals
    # A dict comprehension — build the whole map in one expression, like
    # std::map<std::string, Score> crit; for (auto& [code,_,_,_,_] : CRITERIA)
    #     crit[code] = {0.0, 0.0};
    # The `_` names are throwaway bindings for the unused tuple fields.
    crit = {code: {"awarded": 0.0, "max": 0.0}
            for code, _, _, _, _ in fa.CRITERIA}
    for sub, it in items.items():
        # re.match() anchors at the START of the string (unlike
        # re.search) and returns a match object or None, so this reads
        # "sub-item code that begins with S/R and one digit".
        # ([SR]\d) is capturing group 1: one of S,R then one digit [0-9]
        # (\d). group(1) retrieves it, like m[1].str() in C++.
        m = re.match(r"([SR]\d)", sub)
        if m and m.group(1) in crit:
            crit[m.group(1)]["awarded"] += it["awarded"]
            crit[m.group(1)]["max"] += it["max"]
    # A criterion cannot score above its own maximum: clamp in place.
    for c in crit.values():
        c["awarded"] = min(c["awarded"], c["max"])

    # sum(... for ...) is a generator expression folded into one number
    # (std::accumulate over a transform). min() is std::min: the automated
    # total is capped at 87 no matter what the rows add up to.
    awarded = min(sum(c["awarded"] for c in crit.values()), AUTOMATED_MAX)
    max_total = sum(c["max"] for c in crit.values())

    # 5. feedback inputs
    # List comprehensions with a filter: keep only the flag rows, i.e.
    # [row for (row : rows) if (row.status == "flag")].
    flags = [r for r in rows if r["status"] == "flag"]
    # skip rows: a defence run that crashed/timed out — "not evidenced".
    # They carry max=0, never zero a rubric item (defence routing above
    # only reacts to status == "fail"), and render as an informational
    # note instead of an accusation.
    skips = [r for r in rows if r["status"] == "skip"]
    # problems: list of 3-element tuples (criterion code, message lines,
    # the row itself) — like std::vector<std::tuple<str, vector<str>, Row>>.
    problems = []
    for row in rows:
        ts = row["ts"]
        if ts in fa.SUPPRESSED:
            continue        # `continue` = `goto` past the rest of the loop
        is_defence_fail = (ts in fa.DEFENCE_TESTS and row["status"] == "fail"
                           and row["max"] <= 0)
        # Only rows that lost marks produce feedback; flag rows are
        # observations handled later by flag_note(), and a not_run row
        # (no data because the build failed) carries nothing to say —
        # the build failure itself is reported separately below.
        if row["status"] not in ("fail", "partial") and not is_defence_fail:
            continue
        # Belt-and-braces: re-check not_run after the build gate. (In
        # practice the line above already dropped it, since not_run is
        # neither "fail" nor "partial".)
        if not build_ok and row["status"] == "not_run":
            continue
        m = re.match(r"([SR]\d)", row["sub_item"])
        if not m or m.group(1) not in crit:
            continue
        # fa.student_message() picks the Afrikaans message for this test id
        # and returns [] when the test has no message of its own.
        lines = fa.student_message(row)
        if lines:           # a non-empty list is truthy (see truthiness)
            problems.append((m.group(1), lines, row))

    # C++: returning an aggregate struct built on the spot; each caller
    # reads the fields it needs by name.
    return {
        "crit": crit,
        "awarded": awarded,
        "max_total": max_total,
        "build_ok": build_ok,
        "build_row": ts01,
        "flags": flags,
        "skips": skips,
        "problems": problems,
        "script_errors": script_errors,
        "rows": rows,
        "submission": None,
    }


# ---------------------------------------------------------------------------
# Render (VPL evaluation output format)
# ---------------------------------------------------------------------------
def _fmt(aw, mx):
    """Purpose: format one "awarded/max" cell of the rubric table.

    Parameters: aw (number) - marks awarded. mx (number) - marks possible.
    Returns: str - "12/15", or "12.5/15" when a value is not whole.
    """
    # Nested helper: a lambda-like local function f(), visible only here.
    # float() converts to a Python float (like a cast); .is_integer() is
    # true for values such as 12.0. The conditional expression
    # `X if cond else Y` is the C++ ternary ?: — note the order:
    # value FIRST, then the condition.
    def f(v):
        """Purpose: print one number as an integer when whole, else 1 decimal.

        Parameters: v (number) - a value that was converted to float.
        Returns: str - "12" or "12.5" (printf's %d / %.1f).
        """
        v = float(v)
        return "%d" % v if v.is_integer() else "%.1f" % v
    # "%s/%s" % (a, b) formats both parts as text and joins with "/".
    return "%s/%s" % (f(aw), f(mx))


def _table(agg):
    """Purpose: build the Afrikaans rubric table as VPL ">"-prefixed lines.

    Parameters: agg (dict) - the aggregate() result (uses "crit" and
        "awarded").
    Returns: list of str - one header line, one line per criterion and a
        total line; the Per_Hand column is always 0 because the human's
        13 marks are not known here.
    """
    # max() over a generator: the widest criterion name, so every row can
    # be padded to the same width.
    namew = max(len(name) for _, name, _, _, _ in fa.CRITERIA)
    lines = ["> %-*s  %6s  %11s  %8s" % (namew, "Kriterium", "Totaal",
                                         "Outomaties", "Per_Hand")]
    tmaw = tha = 0        # chained assignment: both names bind to 0
    # Unpacking a 5-tuple per loop, like structured bindings
    # auto [code, name, total, amax, hmax] : CRITERIA.
    for code, name, total, amax, hmax in fa.CRITERIA:
        c = agg["crit"][code]
        # "%-*s" left-pads a string to a width given as an argument;
        # "%6d" right-aligns an integer in 6 columns (printf semantics).
        lines.append("> %-*s  %6d  %11s  %8s"
                     % (namew, name, total, _fmt(c["awarded"], amax),
                        _fmt(0, hmax)))
        tmaw += amax
        tha += hmax
    # sum(t for ...) folds the generator of totals into one number.
    lines.append("> %-*s  %6d  %11s  %8s"
                 % (namew, "Totaal", sum(t for _, _, t, _, _ in fa.CRITERIA),
                    _fmt(agg["awarded"], tmaw), _fmt(0, tha)))
    return lines


def _build_log_lines(build_row):
    """Purpose: extract the useful assembler/linker errors from the build log.

    Parameters: build_row (dict or None) - the TS01 row; its "log" key holds
        the concatenated nasm/ld output. None or a row without a log is
        treated as an empty log.
    Returns: list of str - up to 8 log lines, each prefixed "> " so VPL
        renders it as a quote line; empty list when nothing error-like.

    Paths are stripped to bare filenames so VPL's filename:number rule
    turns them into clickable line links into prog.asm.
    """
    # `(build_row or {})` = "if build_row is falsy use an empty dict":
    # protects against None (nullptr) before the chained .get().
    # .get("log") or "" = value or default, catching both a missing key
    # (None) and an empty string.
    log = (build_row or {}).get("log") or ""
    out = []
    # .splitlines() splits on \n into a list of lines (like getline in a
    # loop). `for ln in log.splitlines():` iterates the lines directly.
    for ln in log.splitlines():
        ln = ln.strip()              # strip() trims surrounding whitespace
        # Skip blank lines and the "$ <command>" echo lines vpl_common
        # writes before each build step. `not ln` is the empty string,
        # which is false.
        if not ln or ln.startswith("$"):
            continue
        # re.sub() = std::regex_replace: erase the directory part of a
        # path to prog.asm / IO32Linux.asm, keeping the bare file name.
        # Pattern tokens:
        #   \S*         any run of NON-whitespace characters (directory)
        #   [/\\]       one slash or backslash (\\ escapes the backslash)
        #   ( ... )     capturing group 1: the file name itself
        #   prog\.asm   an escaped "." matches a literal dot
        # r"\1" is the replacement: group 1 (like "$1"/\1 in C++ regex).
        ln = re.sub(r"\S*[/\\](prog\.asm|IO32Linux\.asm)", r"\1", ln)
        # re.search(...) with re.IGNORECASE (std::regex::icase): true when
        # the line contains an error, a warning, an undefined symbol or a
        # source location in prog.asm (VPL turns "prog.asm:12" into a link).
        # Alternation | binds loosest, so it is "error OR warning OR ...".
        if re.search(r"error|warning|undefined|prog\.asm:\d+", ln,
                     re.IGNORECASE):
            out.append("> " + ln)
        if len(out) >= 8:             # len() is .size(): cap the list
            break
    return out


def _transcript(subdir):
    """Purpose: capture the student's output on the documented example.

    Parameters: subdir (str) - the submission directory containing "prog".
    Returns: list of str or None - up to 24 output lines each prefixed
        "> ", ["(geen uitvoer)"] when the program printed nothing, or
        None when there is no built program / it could not be run.
    Evidence for the human R6 checklist items (label wording, layout).
    """
    exe = os.path.join(os.path.abspath(subdir), "prog")
    if not os.path.isfile(exe):        # isfile() = std::filesystem::exists
        return None
    try:
        # vc.vector_stdin(vc.VECTORS["V1"]) builds the example input
        # "6 4 5\n"; run_program pipes it to the program's stdin and
        # returns {"stdout", "stderr", ...}.
        res = vc.run_program(exe, vc.vector_stdin(vc.VECTORS["V1"]),
                             timeout=5.0)
    except Exception:
        # try/except is try/catch: any failure to launch or read the
        # program just means "no transcript" (Exception = most errors).
        return None
    out = res["stdout"]
    if not out:                        # empty string is false -> no output
        return ["(geen uitvoer)"]
    # Slicing: splitlines()[:24] = first 24 lines (substr(0, 24); the end
    # bound is exclusive and an omitted bound means "to the end").
    return ["> " + ln for ln in out.splitlines()[:24]]


def render(agg, subdir):
    """Purpose: turn the aggregate into the VPL feedback lines (Afrikaans).

    Parameters: agg (dict) - the aggregate() result.
                subdir (str) - submission dir (for the example transcript).
    Returns: list of str - the comment lines; vpl_report.emit() prints each
        one prefixed "Comment :=>> " and appends the grade line.
    """
    lines = []
    crit = agg["crit"]               # just a shorter local name for the map

    # --- headline ---------------------------------------------------------
    if agg["build_ok"]:
        # %-format with 2 placeholders: the "awarded/87" cell, then 13.
        lines.append(_lint("- Automatiese evaluering: %s outomaties; %d word "
                            "nog handeem"
                            % (_fmt(agg["awarded"], AUTOMATED_MAX), HUMAN_MAX)))
    else:
        # \u2014 is the em dash written as a Unicode escape (any code point
        # may be spelled \uXXXX); it stays a normal string character.
        lines.append(_lint("- Automatiese evaluering: nie saamgestel nie \u2014 "
                            "die outomatiese component is 0"))

    lines.extend(_table(agg))

    if agg["script_errors"]:
        # "; ".join(list) concatenates with a separator (the opposite of
        # .split()). stderr is VPL's log, never shown to the student.
        print("WARNING: script problems: " + "; ".join(agg["script_errors"]),
              file=sys.stderr)

    # --- build failure: the DA1 cap rule, in DA1's own words -------------
    if not agg["build_ok"]:
        lines.append(_lint("- Oplossings wat nie suksesvol saamstel nie, "
                           "word beperk tot 'n maksimum van 40%."))
        # `agg["build_row"] or {...}`: when there is no TS01 row at all,
        # substitute a dummy row so student_message() still returns the
        # generic "could not be assembled" line.
        for msg in fa.student_message(agg["build_row"] or {"ts": "TS01",
                                                            "detail": ""}):
            lines.append(_lint(msg))
        lines.extend(_build_log_lines(agg["build_row"]))

    # --- specific feedback, criterion by criterion ------------------------
    any_pass = []        # criteria awarded in full, listed at the end
    for code, name, total, amax, hmax in fa.CRITERIA:
        c = crit[code]
        # break exits the whole loop (like `break` in C++): once the build
        # failed nothing more is listed per criterion.
        if not agg["build_ok"]:
            break
        if c["awarded"] >= amax:
            any_pass.append(code)
            continue     # this criterion is complete: no "-Rn: x/y" line
        lost = amax - c["awarded"]
        # round(lost, 1) rounds to one decimal; "%g" prints the shortest
        # form (12 not 12.0).
        lines.append(_lint("- %s: %s (-%s)"
                           % (name, _fmt(c["awarded"], amax),
                              ("%g" % round(lost, 1)))))
        seen = set()        # std::set<std::string>: prints each message once
        for pcode, msgs, row in agg["problems"]:
            if pcode != code:
                continue
            for m in msgs:
                if m in seen:      # `in` on a set = fast membership test
                    continue
                seen.add(m)        # .add() = insert
                lines.append(_lint(m))

        # informational: defence runs that crashed (status "skip") — the
        # property was not evidenced; nothing is deducted, but the student
        # should know the program faulted on that probe input
        for srow in agg.get("skips") or []:
            # `or []` guards a missing key (None) so the loop is safe.
            sm = re.match(r"([SR]\d)", srow.get("sub_item") or "")
            if not sm or sm.group(1) != code:
                continue
            note = fa.skip_note(srow)
            if note and note not in seen:
                seen.add(note)
                lines.append(_lint(note))

    if any_pass:
        lines.append("- Wat reeds korrek is")
        # ", ".join(list) = join with ", " (the opposite of .split()).
        lines.append(_lint("Volledig outomaties korrek: "
                           + ", ".join(any_pass) + "."))

    # --- closing: the human checklist (06 section 3, verbatim) ------------
    lines.append("- Om nog handeem te word (%d punte)" % HUMAN_MAX)
    # Observation notes from flag rows: triples (sub-item, test id, text),
    # i.e. a vector of small structs.
    notes = []
    for f in agg["flags"]:
        note = fa.flag_note(f)
        if note:                  # None means "nothing worth saying"
            notes.append((f["sub_item"], f["ts"], note))

    def notes_for(*keys):
        """Purpose: pull out the notes whose (sub_item, ts) is requested.

        Parameters: *keys - any number of (sub_item, ts) tuples (varargs:
            `*args` packs them into a tuple of pairs).
        Returns: list of triples taken out of `notes`; the remaining notes
            stay in `notes` for the later "general observations" section.
        """
        out, rest = [], []
        for sub, ts, note in notes:
            # The conditional expression `(out if cond else rest)` picks
            # the destination list (the C++ ternary ?:), then .append()
            # adds the triple to it.
            (out if (sub, ts) in keys else rest).append((sub, ts, note))
        # Slice assignment notes[:] = rest rewrites the OUTER `notes`
        # list in place (a plain `notes = rest` would only rebind the
        # local name and the caller would never see the removal).
        notes[:] = rest
        return out

    for code, name, total, amax, hmax in fa.CRITERIA:
        # List comprehension with a filter: this criterion's checklist rows.
        items = [c for c in fa.CHECKLIST if c[0] == code]
        if not items:             # no human marks under this criterion
            continue
        lines.append(_lint("%s (%d punte):" % (name, hmax)))
        # enumerate(items) yields (index, element) pairs, like
        # for (int i = 0; i < items.size(); ++i) with items[i].
        for i, (_, question, award) in enumerate(items):
            lines.append(_lint("%s: %s  [%s]" % (code, question, award)))
            # Attach the relevant observation right under its own question:
            # S1 item 0 <-> H1a/TS06, S1 item 1 <-> H1b/TS07,
            # R6 items 0/1 <-> H6a/H6b (both fed by TS37's transcript note).
            if code == "S1" and i == 0:
                lines.extend(_lint(n) for _, _, n
                             in notes_for(("H1a", "TS06")))
            elif code == "S1" and i == 1:
                lines.extend(_lint(n) for _, _, n
                             in notes_for(("H1b", "TS07")))
            elif code == "R6" and i == 0:
                lines.extend(_lint(n) for _, _, n
                             in notes_for(("H6a", "TS37")))
            elif code == "R6" and i == 1:
                lines.extend(_lint(n) for _, _, n
                             in notes_for(("H6b", "TS37")))

    # Whatever notes were not consumed above are printed as general ones.
    if notes:
        lines.append(_lint("Algemene waarnemings:"))
        lines.extend(_lint(n) for _, _, n in notes)

    # transcript for the R6 checklist (evidence in hand for the marker)
    tr = _transcript(subdir)
    if tr:                          # a non-empty list is truthy
        lines.append(_lint("Uitvoer-transkrip (voorbeeld-invoer 6, 4, 5):"))
        lines.extend(tr)            # each transcript line becomes one line

    # --- next step --------------------------------------------------------
    # Only offer advice when something is still automatable: a perfect 87
    # or a failed build needs no "next step".
    if agg["build_ok"] and agg["awarded"] < AUTOMATED_MAX:
        lines.append("- Volgende stap")
        lines.append(_lint("Werk die kriteria hierbo af, begin by die hoogste "
                           "afgelope punte; toets daarna met die voorbeeld-"
                           "invoer 6, 4, 5 en beheer die uitvoer volgorde "
                           "(Som, Produk, Deel antwoord, Modulus, Gemiddeld)."))

    return lines


def grade_of(agg):
    """Purpose: convert the automated award into the VPL grade string.

    Parameters: agg (dict) - the aggregate() result ("awarded", 0-87).
    Returns: str - the award scaled to $VPL_GRADEMAX (100 by default),
        rounded to one decimal with trailing zeros/dot stripped ("87",
        "42.5"), ready for the "Grade :=>>" line.
    """
    award = agg["awarded"]
    try:
        # os.environ.get(key, default) reads an environment variable as a
        # string with a fallback; `or 100` also treats "" as absent.
        # float() converts the text to a number and raises ValueError if
        # it is not numeric.
        gmax = float(os.environ.get("VPL_GRADEMAX") or 100)
    except ValueError:
        # try/catch: a malformed VPL_GRADEMAX silently falls back to 100.
        gmax = 100.0
    # abs(x - 100) > 1e-9: epsilon comparison — VPL sometimes asks for a
    # 100-mark scale, which needs no rescaling at all.
    if abs(gmax - 100.0) > 1e-9:
        award = award * gmax / 100.0
    # "%.1f" % round(...) prints one decimal (printf), then the two
    # .rstrip("0")/.rstrip(".") calls trim "42.50" -> "42.5" and "87.0" ->
    # "87" (rstrip removes the given characters from the RIGHT end only).
    return ("%.1f" % round(award, 1)).rstrip("0").rstrip(".")


def emit(lines, grade):
    """Purpose: print the report in VPL's evaluation-output format.

    Parameters: lines (list of str) - the comment lines from render().
                grade (str) - the final grade from grade_of().
    Returns: None. Side effect: writes "Comment :=>> <line>" per line and
        one "Grade :=>> <grade>" line to stdout (VPL parses both prefixes).
    """
    for ln in lines:
        print("Comment :=>> " + ln)
    print("Grade :=>> " + str(grade))   # str() converts a number to text


def main():
    """Purpose: command-line entry point: parse arguments, run, emit.

    Parameters: none (reads sys.argv through argparse).
    Returns: int - process exit status: 0 on success, 1 when prog.asm is
        missing or the evaluation itself crashed (the report is still
        emitted with grade 0 so VPL never shows an empty evaluation).
    """
    # argparse parses sys.argv for us: a positional optional argument
    # (nargs="?" -> defaults to "." when absent) plus --support/--timeout
    # options. description/help are what `--help` prints.
    ap = argparse.ArgumentParser(
        description="DA1 VPL report: aggregate the test suite into "
                    "VPL evaluation output")
    ap.add_argument("submission", nargs="?", default=".",
                    help="directory containing prog.asm (default: cwd)")
    ap.add_argument("--support", default=None,
                    help="directory with IO.inc / IO32Linux.asm "
                         "(default: $DA1_SUPPORT_DIR, ../nasm_supporting_files,"
                         " or cwd)")
    ap.add_argument("--timeout", type=float, default=None)
    # args is an object (namespace) with .submission, .support, .timeout.
    args = ap.parse_args()

    t0 = time.time()               # start of the timing line on stderr

    # os.path.join builds a path with the platform separator; isfile()
    # tests existence. With no prog.asm there is nothing to test.
    if not os.path.isfile(os.path.join(args.submission, "prog.asm")):
        emit(["- Outomatiese evaluering: prog.asm nie gevind nie.",
              "Geen program om te evalueer nie."], "0")
        return 1

    try:
        results = run_suite(args.submission, support=args.support,
                            timeout=args.timeout)
        agg = aggregate(results)
        agg["submission"] = args.submission
        lines = render(agg, args.submission)
        grade = grade_of(agg)
    except Exception as e:                       # never a broken evaluation
        # catch-all: even an unexpected error must produce a VPL report,
        # so the student sees "the marking system failed", not silence.
        emit(["- Outomatiese evaluering kon nie voltooi word nie.",
              "Fout in die evalueringstelsel: %s" % e], "0")
        # %r is repr(): the quoted, escaped form of the exception, for the
        # maintainer's log on stderr only.
        print("FATAL: %r" % e, file=sys.stderr)
        return 1

    emit(lines, grade)
    # Timing/summary line for the maintainer (stderr, not student-facing):
    # %.1fs = one decimal + "s" seconds, %d an integer.
    print("vpl_report: %.1fs, award=%s, max=%s, lint=%d"
          % (time.time() - t0, agg["awarded"], agg["max_total"],
             len(_lint_warnings)), file=sys.stderr)
    # Every line that slipped an internal id into the feedback is reported
    # so a vocabulary-contract violation can never pass unnoticed.
    for w in _lint_warnings:
        print("VOCABULARY-CONTRACT VIOLATION: " + w, file=sys.stderr)
    return 0


# The entry point: this block runs only when the file is executed
# directly (python3 vpl_report.py), NOT when it is imported as a module
# — __name__ is then "__main__" only for the top-level script.
# sys.exit() sets the process exit status (0 = success).
if __name__ == "__main__":
    sys.exit(main())
