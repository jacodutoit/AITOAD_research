#!/usr/bin/env python3
"""Student-facing feedback dictionary for DA1 (Afrikaans).

VOCABULARY CONTRACT (see 09.VPL_auto_marker_generation.md)

Students see only:
  * the DA1 assignment text itself (DA1.docx), and
  * the weighting table of 06.Marking_rubric.md section 1.

Therefore every rendered string in this module must stay inside that
vocabulary: rubric criterion codes/names (S1, R1-R6), DA1's own terms
(Som, Produk, Deel antwoord, Modulus, Gemiddeld, the example inputs,
the output order, the 40% rule), and ordinary assembly terminology.

FORBIDDEN in rendered text (internal ids — keys of this dict only):
    TSnn (test specs), Mnn (misconceptions), Enn (evidence),
    Vn (vector names), Tn (taxonomy types), Hn x (checklist ids).

The renderer in vpl_report.py lints every emitted line against these.
Messages quote concrete inputs and expected values (agreed: fully
formative hints, mirroring DA1's worked example style).
"""

import re               # re.search/re.match: pattern matching in row details

import vpl_common as vc  # vc.VECTORS (input catalogue), vc.matched()

# ---------------------------------------------------------------------------
# Rubric presentation — exactly 06.Marking_rubric.md section 1
# ---------------------------------------------------------------------------
# C++: a list of 5-element tuples, like
#      std::vector<std::tuple<std::string, std::string, int, int, int>>
#      or a small struct {code; name; total; automated; human;}.
# (code, display name, total, automated, human)
CRITERIA = [
    ("S1", "S1 \u2014 Build & framework compliance", 15, 10, 5),
    ("R1", "R1 \u2014 Input handling", 10, 10, 0),
    ("R2", "R2 \u2014 Sum calculation", 10, 10, 0),
    ("R3", "R3 \u2014 Product calculation", 10, 10, 0),
    ("R4", "R4 \u2014 Integer division & modulus", 15, 12, 3),
    ("R5", "R5 \u2014 Average calculation", 20, 20, 0),
    ("R6", "R6 \u2014 User-friendly output", 20, 15, 5),
]

# Human checklist, verbatim from 06 section 3 (English questions are the
# marker's prompts; they close the feedback block). (criterion, question, award)
# The award is a slash-separated string of the three credit levels
# ("3 / 1.5 / 0") — printed as-is for the human marker, never computed.
CHECKLIST = [
    ("S1", "Are data declarations sized with intent (`dd` for integers, "
            "no oversized/wrong-type reservations)?", "3 / 1.5 / 0"),
    ("S1", "Is the program complete (no abandoned/stubbed sections)?",
     "2 / 1 / 0"),
    ("R4", "Is the division set-up correct in context (`cdq`/`xor edx,edx` "
            "present, divisor a value not an address)?", "2 / 1 / 0"),
    ("R4", "Is register discipline correct (quotient `eax`, remainder `edx`, "
            "results protected around macro calls)?", "1 / 0.5 / 0"),
    ("R6", "Are prompt/label wordings acceptable Afrikaans (spelling, "
            "sensible prompts)?", "2 / 1 / 0"),
    ("R6", "Overall user-friendly: could a reader pair every value with its "
            "meaning effortlessly (newlines, consistency)?", "3 / 1.5 / 0"),
]

# Tests whose output never reaches the student (framework limitation or
# internal routing device) — 09 documents each suppression.
# C++: std::set<std::string> SUPPRESSED = {"TS32", "TS37"}; — a set has
# fast membership tests (`x in SUPPRESSED` is the same idea as count()).
SUPPRESSED = {"TS32", "TS37"}

# Defence tests: a failure zeroes the rubric item named in sub_item
# (07.Test_specifications.md section 5, note 1). Also a std::set: the
# aggregate() rule "failed defence -> item = 0" looks ids up here.
DEFENCE_TESTS = {"TS31", "TS33", "TS34", "TS35", "TS36"}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _in3(name):
    """Purpose: render one input vector as the student-facing "A=, B=, C=".

    Parameters: name (str) - vector key into vc.VECTORS, e.g. "V1".
    Returns: str - "A=6, B=4, C=5" for V1, quoted in every message that
        must name the exact inputs the student's program was fed.
    """
    v = vc.VECTORS[name]          # dict lookup by key, like map.at(name)
    # "%d, %d, %d" % (x, y, z) is printf with three %d integers.
    return "A=%d, B=%d, C=%d" % (v["A"], v["B"], v["C"])


def _in3_ab(name):
    """Purpose: render only A and B of a vector (tests where C varies).

    Parameters: name (str) - vector key into vc.VECTORS.
    Returns: str - "A=6, B=4".
    """
    v = vc.VECTORS[name]
    return "A=%d, B=%d" % (v["A"], v["B"])


def _split_group(row, names):
    """Purpose: split vector names into (passed, failed) using the row's evidence.

    Parameters: row (dict) - a test row; may carry "observed" (map of
        vector -> match string), "correct" (list of vector names) or only
        a "detail" sentence naming the correct vectors.
        names (list of str) - the vector names this test covers.
    Returns: tuple of two lists ([passed names], [failed names]); when the
        row carries no usable evidence every name is reported as failed.
    """
    obs = row.get("observed")
    # isinstance(x, dict) checks the type (like a dynamic_cast that never
    # throws): the first branch needs a real map of str -> str.
    # all(...) over a generator is std::all_of: every value must be a str.
    if isinstance(obs, dict) and obs and all(
            isinstance(v, str) for v in obs.values()):
        # List comprehension with a filter; vc.matched() treats both an
        # "exact" and a "present" match as evidence.
        ok = [n for n in names if vc.matched(obs.get(n, "none"))]
        return ok, [n for n in names if n not in ok]
    corr = row.get("correct")
    if isinstance(corr, list):
        ok = [n for n in names if n in corr]   # `in` on a list = contains
        return ok, [n for n in names if n not in ok]
    # Last resort: parse the English detail line, e.g. "correct on V2, V3".
    # re.search() finds the first match anywhere (std::regex_search).
    m = re.search(r"correct on ([A-Za-z0-9, ]+)", row.get("detail", ""))
    if m:
        # m.group(1) is the captured name list; `n.strip() in m.group(1)`
        # is a substring test (std::string::find != npos).
        ok = [n for n in names if n.strip() in m.group(1)]
        return ok, [n for n in names if n not in ok]
    # No evidence at all: claim nothing passed (never guess credit).
    return [], list(names)


def _group_msg(row, names, key, label):
    """Expected-value message for a vector-group test (student vocabulary).

    Parameters: row (dict) - the test row (its "observed"/"correct"/
        "detail"/"faulted" fields say which vectors passed).
        names (list of str) - vectors covered by this test.
        key (str) - VECTORS key of the expected value ("som", "deel", ...).
        label (str) - student-facing label ("Som", "Deel antwoord", ...).
    Returns: list of Afrikaans message fragments; empty when every vector
        passed (aggregate() then renders no message at all).

    The failed vectors are split into two kinds:
      * wrong value  -> "Verkeerd: <input> → <label> <expected>"
      * run faulted  -> "die program het gekras" — a crash produced no
        value to judge, so we must NOT accuse the student of printing a
        wrong number they never printed (crash wording, D2).
    """
    ok, bad = _split_group(row, names)
    faulted = set(row.get("faulted") or [])   # set() for fast membership tests
    parts = []
    # A list of fragments that the caller may join; each fragment is a
    # complete sentence for the student.
    if ok:
        # "; ".join(...) builds one string from the per-vector fragments.
        parts.append("Wel korrek: "
                     + "; ".join("%s \u2192 %s %d" % (_in3(n), label,
                                                      vc.VECTORS[n][key])
                                 for n in ok) + ".")
    # Wrong-but-printed vs crashed: only the former may be called wrong.
    wrong = [n for n in bad if n not in faulted]
    crashed = [n for n in bad if n in faulted]
    if wrong:
        parts.append("Verkeerd: "
                     + "; ".join("%s \u2192 %s %d" % (_in3(n), label,
                                                      vc.VECTORS[n][key])
                                 for n in wrong) + ".")
    if crashed:
        parts.append("Die program het gekras op hierdie invoer, dus kon %s "
                     "nie bevestig word nie: %s."
                     % (label, "; ".join(_in3(n) for n in crashed)))
    return parts


def _missing_list(row, key, fallback_map=None):
    """Purpose: extract which named things (labels, prompts) are missing.

    Parameters: row (dict) - the test row.
        key (str) - row field holding the evidence: a dict of name ->
            found(bool), a list of missing names, or nothing (then the
            "missing: a, b" part of "detail" is parsed instead).
        fallback_map (dict or None) - optional map from internal keys to
            student-facing names (e.g. {"mod": "Modulus"}).
    Returns: list of str - the missing names, translated through
        fallback_map when given; [] when the row shows nothing missing.
    """
    vals = row.get(key)
    if isinstance(vals, dict):
        # Dict comprehension: keep the keys whose value is falsey, i.e.
        # the names the test could NOT find.
        vals = [k for k, v in vals.items() if not v]
    if isinstance(vals, list) and vals:
        # List comprehension with an optional translation per element.
        return [fallback_map.get(v, v) if fallback_map else v for v in vals]
    # Fall back to the English detail line "missing: mod, gem".
    # re.search + a capturing group, split(",") on the captured text.
    m = re.search(r"missing: (.+)", row.get("detail", ""))
    if m:
        return [fallback_map.get(v.strip(), v.strip())
                if fallback_map else v.strip()
                for v in m.group(1).split(",")]
    return []


# ---------------------------------------------------------------------------
# Per-test student messages (Afrikaans).  Each entry: row -> [lines].
# Only rendered for status in (fail, partial).
# ---------------------------------------------------------------------------
# Internal label key -> the exact word the student's output must contain.
# A dict (map) keyed by a string; used by _missing_list() as fallback_map
# so a row reporting "mod" says "Modulus" to the student.
_LABEL_MAP = {"som": "Som", "produk": "Produk", "deel": "Deel antwoord",
              "mod": "Modulus", "gem": "Gemiddeld",
              "gemiddeld": "Gemiddeld"}

# C++: std::map<std::string, std::function<std::vector<std::string>(Row&)>>.
# _MSG holds one message function per test id; _msg() below fills it.
_MSG = {}


def _msg(ts):
    """Purpose: decorator that registers a message function under a test id.

    Parameters: ts (str) - the test id, e.g. "TS14".
    Returns: the decorator itself, which takes the function and stores it.
    Used as @_msg("TS14") on the line above a def: Python calls _msg first,
    then applies its result to the function — like a C++ attribute/annotation.
    """
    def deco(fn):
        """Purpose: the inner decorator: store `fn` under the test id.

        Parameters: fn (function) - the message builder being registered.
        Returns: the same function, unchanged, so the name still refers
            to it after the decorator runs.
        """
        _MSG[ts] = fn     # register: _MSG["TS14"] = the function object
        return fn         # hand the function back unchanged
    return deco


@_msg("TS01")
def _ts01(row):
    """Purpose: build-failure message naming the step that failed.

    Parameters: row (dict) - the TS01 build row ("detail"/"stage" say
        which step: nasm_prog, nasm_io or ld).
    Returns: list of one Afrikaans line telling the student which tool
        failed and pointing at the error printed above it in the report.
    """
    # re.search + group(1): pull the stage word out of the English detail
    # line ("stage: ld"); the conditional expression provides the fallback
    # row["stage"] (or "" when neither exists).
    m = re.search(r"stage: (\w+)", row.get("detail", ""))
    stage = m.group(1) if m else (row.get("stage") or "")
    # Map stage -> what failed, in the student's own vocabulary. Dict of
    # three entries; the values are plain strings that wrap onto lines.
    why = {"nasm_prog": "die program (prog.asm) kon nie saamstel nie",
           "nasm_io": "die voorsieningskode (IO32Linux.asm) kon nie "
                      "saamgestel word nie",
           "ld": "die koppelaar kon nie 'n program produseer nie"}
    # .get(stage, default): lookup with a default for an unknown stage,
    # so a new stage never crashes the report.
    return [why.get(stage, "die opdrag kon nie saamgestel word nie")
            + " \u2014 sien die fout hierbo."]


@_msg("TS02")
def _ts02(row):
    """Purpose: report which parts of the prescribed template are missing.

    Parameters: row (dict) - the TS02 static row; "checks" lists the
        missing framework pieces (or detail carries the list).
    Returns: list of one line naming the missing pieces, or the generic
        "template structure incomplete" line when no list is available.
    """
    missing = _missing_list(row, "checks")
    # Map internal check keys to the text the student sees (raw source
    # fragments stay verbatim: they appear in the student's own file).
    names = {
        '%include "IO.inc"': '%include "IO.inc"',
        "BITS 32": "BITS 32",
        "three sections": "die drie seksies (section .data, section .text, "
                          "section .bss)",
        "global _start": "global _start",
    }
    if missing:
        # ", ".join(generator) builds the comma-separated name list.
        return ["Sommige raamwerk-dele van die voorskrewe sjabloon ontbreek: "
                + ", ".join(names.get(m, m) for m in missing) + "."]
    return ["Die voorskrewe sjabloon-struktuur (%include \"IO.inc\", BITS 32, "
            "die drie seksies, global _start) is nie volledig nie."]


@_msg("TS03")
def _ts03(row):
    """Purpose: tell the student they bypassed the prescribed macros.

    Parameters: row (dict) - the TS03 row (unused; the message is fixed).
    Returns: list of one line: direct int 0x80/syscall calls were found;
        use only the IO.inc macros, naming all five.
    """
    # Note \" inside the string: an escaped double quote, so the Afrikaans
    # text keeps its quotation marks without ending the literal.
    return ["Jy het direkte stelsel-aanrope (int 0x80 / syscall) gebruik. "
            "Gebruik net die voorsiene makros uit IO.inc: InputInt, "
            "OutputStr, OutputInt, OutputUInt en Exit."]


@_msg("TS04")
def _ts04(row):
    """Purpose: report macro/instruction families absent from the code.

    Parameters: row (dict) - the TS04 row; "families" or "detail" names
        the missing parts (e.g. output macros, arithmetic rules).
    Returns: list of one line naming them, or the generic expectation
        line when the row carries no list.
    """
    missing = _missing_list(row, "families")
    if missing:
        # \u00ebl = the escape \u00eb ("ë", e-umlaut) followed by a
        # literal l, so re\u00ebls reads "reëls" — the escape keeps the
        # file plain ASCII while still printing the correct character.
        return ["Sommige benodigde dele ontbreek in jou kode: "
                + ", ".join(missing) + ". Die opdrag verwag die voorsiene "
                "uitvoermakros en rekenkundige re\u00ebls "
                "(add, mul/imul, div/idiv)."]
    return ["Die opdrag verwag die voorsiene uitvoermakros en die "
            "rekenkundige re\u00ebls add, mul/imul en div/idiv."]


@_msg("TS05")
def _ts05(row):
    """Purpose: count the InputInt calls the program actually makes.

    Parameters: row (dict) - the TS05 row; "count" is the number found.
    Returns: list of one line stating the count found and that exactly
        three (A, B, C) are required; "nie drie" when count is absent.
    """
    n = row.get("count")
    # Ternary inside the format: use the number when present, else the
    # word "nie drie" ("not three"). %s formats either as text.
    return ["Daar is %s InputInt-aanrope; die opdrag vereis presies drie "
            "(vir A, B en C)." % (n if n is not None else "nie drie")]


@_msg("TS10")
def _ts10(row):
    """Purpose: the three input prompts (Voer A/B/C in) are wrong or absent.

    Parameters: row (dict) - the TS10 row; "missing" lists absent prompts,
        status "partial" means all three exist but in the wrong order.
    Returns: list of one line: either the ordering fault, the list of
        missing prompts, or the general expectation (prompt for A, B, C
        in that order).
    """
    missing = row.get("missing") or []   # `or []` guards a missing key
    if row["status"] == "partial":
        # All prompts found, but the program asked for them out of order.
        return ["Die drie invoer-boodskappe verskyn wel, maar nie in die "
                "volgorde A, B, C nie \u2014 die program moet eers vir A, "
                "dan vir B, dan vir C prompt (bv. \"Voer A in: \")."]
    if missing:
        # Name exactly which prompts could not be found in the output.
        return ["Ek kan nie al drie die invoer-boodskappe in die uitvoer "
                "vind nie (ontbreek: " + ", ".join(missing) + "). Drie "
                "aparte boodskappe word verwag \u2014 een vir A, een vir "
                "B, een vir C, in daardie volgorde (bv. \"Voer A in: \")."]
    # Nothing specific to report: state the expectation itself.
    return ["Drie aparte invoer-siklusse word verwag: Voer A in, Voer B "
            "in, Voer C in \u2014 in daardie volgorde."]


@_msg("TS11")
def _ts11(row):
    """Purpose: output must change when the input changes (anti-hardcode).

    Parameters: row (dict) - the TS11 row; its "detail" says which fault
        was seen ("hardcoded", "no output") and status may be "partial"
        (one of the two runs crashed).
    Returns: list of one line describing exactly that fault, quoting the
        two inputs V1 and V3 that must produce different results.
    """
    d = row.get("detail", "")
    if "hardcoded" in d:
        # Same output for different inputs -> answers look written down.
        return ["Jou program vertoon presies dieselfde uitvoer vir "
                "verskillende invoer \u2014 die antwoorde lyk vasgeskryf in "
                "plaas van bereken. Met %s en met %s moet die resultate "
                "verskil." % (_in3("V1"), _in3("V3"))]
    if "no output" in d:
        # Neither run printed anything at all.
        return ["Jou program het met geen van die twee invoere enige "
                "uitvoer gelewer nie \u2014 met %s \u00e9n met %s moet die "
                "program resultate vertoon." % (_in3("V1"), _in3("V3"))]
    if row["status"] == "partial":
        # One run worked, the other crashed: report the crash, not a
        # wrong value (the student never got to print one).
        return ["Die uitvoer het met die invoer meegeloop, maar die "
                "program het op een van die twee toetse gekras \u2014 "
                "laat die programme sonder fout loop; die kras self word "
                "hierbo aangegee."]
    # Default: output did not follow the input at all.
    return ["Die uitvoer het nie met die invoer meegeloop nie: met %s "
            "\u00e9n met %s moet die resultate verskil."
            % (_in3("V1"), _in3("V3"))]


@_msg("TS12")
def _ts12(row):
    """Purpose: InputInt's return value must be stored immediately.

    Parameters: row (dict) - the TS12 row; "captures" is how many of the
        three InputInt calls store eax right away (absent = none).
    Returns: list of one line: the requirement (store eax after every
        call) plus either "none of the three" or the count stored.
    """
    n = row.get("captures")
    if not n:            # 0 and None are both false: nothing captured
        return ["Na elke InputInt moet die waarde in eax onmiddellik "
                "weggestoor word (bv. mov [a], eax). Jou kode stoor die "
                "waarde n\u00e1 geen van die drie aanrope nie \u2014 lees "
                "die drie getalle weg en stoor elkeen afsonderlik."]
    # %d formats the integer count into the same sentence.
    return ["Na elke InputInt moet die waarde in eax onmiddellik "
            "weggestoor word (bv. mov [a], eax). Jou kode stoor dit "
            "n\u00e1 %d van die drie aanrope." % n]


@_msg("TS13")
def _ts13(row):
    """Purpose: the stored input must be a full 32-bit value.

    Parameters: row (dict) - the TS13 row; "widths" lists the bit widths
        that were stored (e.g. "8", "16", "32").
    Returns: list of one line: either "stores nothing full-width" or the
        wrong widths found, joined as "8/16".
    """
    widths = row.get("widths") or []
    # sorted(set(...)) = deduplicate (std::set) then sort into a NEW list
    # (sorted never modifies the original; .sort() would sort in place).
    # The filter keeps only widths other than the required 32.
    bad = sorted(set(w for w in widths if w != "32"))
    if not bad:          # nothing wrong found -> nothing stored at all
        return ["Stoor die volledige 32-bit waarde weg (eax, of dword "
                "[var]) n\u00e1 elke InputInt \u2014 jou kode stoor die "
                "invoer nergens as 'n volledige getal nie."]
    # "/".join(bad) merges the widths with slashes, e.g. "8/16".
    return ["Stoor die volledige 32-bit waarde weg (eax, of dword [var]), "
            "nie net al of ax nie \u2014 'n %s-bit stoor berg net 'n deel "
            "van die getal." % "/".join(bad)]


@_msg("TS14")
def _ts14(row):
    """Purpose: the Som on the worked example (6, 4, 5) must be 15.

    Parameters: row (dict) - the TS14 row; "faulted" set when the run
        crashed instead of printing.
    Returns: list of one line: crash wording when the program faulted,
        otherwise "expected Som 15, got something else".
    """
    if row.get("faulted"):
        # Crashed: no value was printed, so we may not claim a wrong one.
        return ["Die program het gekras met %s \u2014 Som 15 kon nie "
                "bevestig word nie." % _in3("V1")]
    return ["Met die voorbeeld %s moet Som 15 wees; jou program het 'n "
            "ander waarde (of geen waarde) getoon." % _in3("V1")]


@_msg("TS15")
def _ts15(row):
    """Purpose: Som must be right on the three additional vectors.

    Parameters: row (dict) - the TS15 row (evidence in observed/correct).
    Returns: list of fragments from _group_msg(): "Wel korrek" per vector
        that worked, "Verkeerd: input → Som N" for wrong values, and
        crash wording for faulted runs. Empty when all passed.
    """
    # V2/V3/V6 are the vectors of ts_r1_sum's group test; "som" is the
    # VECTORS key of the expected value, "Som" the student-facing label.
    return _group_msg(row, ["V2", "V3", "V6"], "som", "Som")


@_msg("TS16")
def _ts16(row):
    """Purpose: the Produk on the worked example must be 24.

    Parameters: row (dict) - the TS16 row ("faulted" when crashed).
    Returns: list of one line: crash wording or "expected Produk 24".
    """
    if row.get("faulted"):
        return ["Die program het gekras met %s \u2014 Produk 24 kon nie "
                "bevestig word nie." % _in3("V1")]
    return ["Met die voorbeeld %s moet Produk 24 wees; jou program het 'n "
            "ander waarde getoon." % _in3("V1")]


@_msg("TS17")
def _ts17(row):
    """Purpose: Produk must be right on vectors V2, V3 and V6.

    Parameters: row (dict) - the TS17 row.
    Returns: list of _group_msg() fragments; empty when all passed.
    """
    return _group_msg(row, ["V2", "V3", "V6"], "produk", "Produk")


def _ts18_msg(row, label, key):
    """Purpose: a printed result stops matching the calculation after input 3.

    Parameters: row (dict) - the TS18 row; "mismatches" lists the input
        vectors where label and value disagreed.
        label (str) - "Som" or "Produk" (which result is affected).
        key (str) - VECTORS key of that result ("som"/"produk"); accepted
            for symmetry with _group_msg() but not used in the body.
    Returns: list of one line: the mismatching inputs (with a hint that a
        later write may overwrite the value), or the general statement
        when the row lists no mismatches.
    """
    bad = row.get("mismatches") or []
    if not bad:
        return ["Die afgedrukte %s stem nie altyd met die berekende waarde "
                "ooreen nie." % label]
    # Suggests the classic fault: the value is overwritten when the
    # program continues reading/printing after the third number.
    return ["Die afgedrukte %s is verkeerd wanneer die program verder "
            "uitvoer na die derde getal, op: %s. Dalk word die waarde "
            "oorskryf voordat dit vertoon word."
            % (label, "; ".join(_in3(n) for n in bad))]


@_msg("TS18")
def _ts18(row):
    """Purpose: TS18 covers both Som (sub_item R2c) and Produk.

    Parameters: row (dict) - the TS18 row; sub_item selects the result.
    Returns: list of one line from _ts18_msg() for the right label.
    """
    # One test id, two rubric items: pick the label by sub_item.
    if row["sub_item"] == "R2c":
        return _ts18_msg(row, "Som", "som")
    return _ts18_msg(row, "Produk", "produk")


@_msg("TS19")
def _ts19(row):
    """Purpose: Deel antwoord 4 and Modulus 4 on the worked example.

    Parameters: row (dict) - the TS19 row ("faulted" when crashed).
    Returns: list of one line: crash wording, or "expected 4 and 4".
    """
    if row.get("faulted"):
        return ["Die program het gekras met %s \u2014 Deel antwoord 4 en "
                "Modulus 4 kon nie bevestig word nie." % _in3("V1")]
    return ["Met die voorbeeld %s moet Deel antwoord 4 en Modulus 4 wees; "
            "jou program het ander waarde(s) getoon." % _in3("V1")]


@_msg("TS20")
def _ts20(row):
    """Purpose: Deel antwoord must be right on vectors V3, V4 and V6.

    Parameters: row (dict) - the TS20 row.
    Returns: list of _group_msg() fragments; empty when all passed.
    """
    return _group_msg(row, ["V3", "V4", "V6"], "deel", "Deel antwoord")


@_msg("TS21")
def _ts21(row):
    """Purpose: Modulus must be right on vectors V2, V3, V5 and V6.

    Parameters: row (dict) - the TS21 row.
    Returns: list of _group_msg() fragments; empty when all passed.
    """
    # vector list must match ts_r4_divmod.ts21's cases (was V3/V4/V6 —
    # a copy/paste bug that reported V4 as wrong for every student)
    return _group_msg(row, ["V2", "V3", "V5", "V6"], "mod", "Modulus")


@_msg("TS22")
def _ts22(row):
    """Purpose: the large-value round trip (V8) — 32-bit arithmetic.

    Parameters: row (dict) - the TS22 row; "faulted" when the run
        crashed, status "partial" when only some of the five results
        were right.
    Returns: list of one line: crash wording, "only part correct", or
        "wrong" — always quoting V8 and the two expected values.
    """
    if row.get("faulted"):
        return ["Die program het gekras met die groot waardes %s \u2014 "
                "die volledige 32-bit rondreis kon nie bevestig word nie."
                % _in3("V8")]
    if row["status"] == "partial":
        # Some of the five results were right: name the two hardest
        # expected values so the student can check those first.
        return ["Met die groot waardes %s is slegs 'n deel van die vyf "
                "resultate korrek \u2014 die volledige 32-bit rondreis word "
                "verwag (Deel antwoord 21474, Modulus 41940)."
                % _in3("V8")]
    return ["Met die groot waardes %s is die resultate verkeerd \u2014 "
            "byvoorbeeld Deel antwoord 21474 en Modulus 41940 word verwag."
            % _in3("V8")]


@_msg("TS23")
def _ts23(row):
    """Purpose: the Gemiddeld on the worked example must be 5.

    Parameters: row (dict) - the TS23 row ("faulted" when crashed).
    Returns: list of one line: crash wording or "expected Gemiddeld 5".
    """
    if row.get("faulted"):
        return ["Die program het gekras met %s \u2014 Gemiddeld 5 kon nie "
                "bevestig word nie." % _in3("V1")]
    return ["Met die voorbeeld %s moet Gemiddeld 5 wees; jou program het 'n "
            "ander waarde getoon." % _in3("V1")]


@_msg("TS24")
def _ts24(row):
    """Purpose: Gemiddeld must be right on vectors V3, V6 and V5.

    Parameters: row (dict) - the TS24 row.
    Returns: list of _group_msg() fragments; empty when all passed.
    """
    return _group_msg(row, ["V3", "V6", "V5"], "gem", "Gemiddeld")


@_msg("TS25")
def _ts25(row):
    """Purpose: diagnose WHY the average is wrong (divides by the wrong thing).

    Parameters: row (dict) - the TS25 row; its "detail" names the fault:
        "one probe" (one of the two probes wrong), "sum/C" (divided by C)
        or neither (did not divide by 3 at all).
    Returns: list of one line: the matching explanation, always quoting
        both probe inputs (10,3,4 -> 5 and 10,3,7 -> 6) and the formula.
    """
    d = row.get("detail", "")
    if "one probe" in d:
        # Which probe failed is not singled out; both expected values are
        # given so the student can find the failing one.
        return ["Die gemiddeld kom nie op albei toetse ooreen nie \u2014 "
                "met %s moet Gemiddeld 5 wees, met %s moet dit 6 wees."
                % ("A=10, B=3, C=4", "A=10, B=3, C=7")]
    if "sum/C" in d:
        # Classic fault: (A+B+C)/C instead of /3 — the second probe
        # exposes it (6 instead of 2).
        return ["Jy deel die som deur C in plaas van deur 3. Met %s is die "
                "gemiddeld 5 (nie 4 nie); met %s is dit 6 (nie 2 nie). "
                "Gemiddeld = (A+B+C)/3, altyd as heelgetal afgekap."
                % ("A=10, B=3, C=4", "A=10, B=3, C=7")]
    # No division by the constant 3 at all.
    return ["Die gemiddeld deur nie deur die konstante 3 gedeel nie. Met %s "
            "moet Gemiddeld 5 wees, met %s moet dit 6 wees. "
            "Gemiddeld = (A+B+C)/3, altyd as heelgetal afgekap."
            % ("A=10, B=3, C=4", "A=10, B=3, C=7")]


@_msg("TS26")
def _ts26(row):
    """Purpose: the five result labels must all appear in the output.

    Parameters: row (dict) - the TS26 row; "missing" holds the absent
        label keys (translated through _LABEL_MAP).
    Returns: list of one line: the missing labels followed by the full
        list of five expected, or the generic "not all five appear".
    """
    missing = _missing_list(row, "missing", _LABEL_MAP)
    if missing:
        # Name what is absent AND spell out all five, so the student can
        # check each one in the prescribed output order.
        return ["Etikette wat ontbreek: " + ", ".join(missing) + ". Alle vyf "
                "word verwag: Som, Produk, Deel antwoord, Modulus, Gemiddeld."]
    # No list came with the row: state the requirement in general.
    return ["Nie al vyf die etikette (Som, Produk, Deel antwoord, Modulus, "
            "Gemiddeld) verskyn in die uitvoer nie."]


@_msg("TS27")
def _ts27(row):
    """Purpose: the five results must appear in the prescribed ORDER.

    Parameters: row (dict) - the TS27 row; "missing" lists absent labels
        (they are charged once in TS26, see the B-rule notes below),
        status "partial" means everything present but out of order.
    Returns: list of one line: missing labels plus either confirmation
        that the present ones ARE ordered (partial), the ordering rule
        with all five missing, "all five present but out of order", or
        "results not in the required order".
    """
    # Rows carry the label keys that are absent (ts_r6_output.ts27), e.g.
    # ["mod"].  _missing_list turns them into the student-facing names.
    missing = _missing_list(row, "missing", _LABEL_MAP)
    if missing:
        if row["status"] == "partial":
            # B-rule: a label's ABSENCE is charged once (TS26/R6a); here
            # we only report it and confirm that the present labels are
            # ordered correctly.
            return ["Etikette wat ontbreek: " + ", ".join(missing) +
                    ". Die etikette wat wel verskyn het, staan in die "
                    "vereiste volgorde: Som, Produk, Deel antwoord, "
                    "Modulus, Gemiddeld."]
        # Missing AND out of order (or order unverifiable): still charge
        # the absence once (TS26) and state the required order.
        return ["Etikette wat ontbreek: " + ", ".join(missing) + ". Alle "
                "vyf word verwag, in hierdie volgorde: Som, Produk, Deel "
                "antwoord, Modulus, Gemiddeld."]
    if row["status"] == "partial":
        # Everything present, but the order is wrong.
        return ["Al vyf etikette verskyn, maar nie in die vereiste "
                "volgorde nie. Die opdrag bepaal: Som, Produk, Deel "
                "antwoord, Modulus, Gemiddeld."]
    # Even the order itself could not be verified (e.g. no usable output).
    return ["Die resultate is nie in die vereiste volgorde vertoon nie: "
            "Som, Produk, Deel antwoord, Modulus, Gemiddeld."]


@_msg("TS28")
def _ts28(row):
    """Purpose: each label must share its line with its own value.

    Parameters: row (dict) - the TS28 row; "missing" lists labels whose
        value could not be paired, status "partial" = all five paired but
        the pairs are crammed onto shared lines.
    Returns: list of one line: "pair them one per line" (with the
        example "Som: 15"), the crammed-lines fault, or the missing
        labels plus the pairing rule.
    """
    missing = _missing_list(row, "missing", _LABEL_MAP)
    if not missing:
        # all five labels found a value: partial here means the pairs are
        # crammed onto shared lines
        if row["status"] == "partial":
            return ["Al vyf etikette is aan hulle eie waardes gekoppel, "
                    "maar hulle is nie elk op een re\u00ebl nie \u2014 "
                    "vertoon elke resultaat as een re\u00ebl (bv. "
                    "\"Som: 15\")."]
        # Not even pairable: state the required "label: value" layout.
        return ["Elke etiket moet direk deur sy eie waarde gevolg word op "
                "dieselfde re\u00ebl (bv. \"Som: 15\"); jou uitvoer kon "
                "nie so gekoppel word nie."]
    # B-rule: labels that could not be paired are charged here only for
    # the pairing itself (their absence is charged once, in TS26)
    return ["Etikette wat nie aan hulle eie waardes gekoppel kon word "
            "nie: " + ", ".join(missing) + ". Elke etiket moet direk deur "
            "sy eie waarde gevolg word op dieselfde re\u00ebl (bv. "
            "\"Som: 15\")."]


@_msg("TS29")
def _ts29(row):
    """Purpose: each of the five results must be printed exactly once.

    Parameters: row (dict) - the TS29 row; "detail" may contain an
        "omitted: a, b" and/or a "repeated labels: a, b" segment.
    Returns: list of one line: the general once-only rule, with a
        "(weggelaat: ...; herhaal: ...)" tail naming the labels when
        the row reported any.
    """
    d = row.get("detail", "")
    notes = []          # short Afrikaans fragments, joined at the end
    # re.search with a LAZY `.+?`: match as FEW characters as possible
    # until the first ";" or the end of the string — `(.+?)(?:;|$)` is
    # capturing group 1 plus a NON-capturing group (?:...) standing for
    # ";" or the end-of-string anchor `$` (no group number is spent on it).
    m = re.search(r"omitted: (.+?)(?:;|$)", d)
    if m:
        # Split the captured list on ",", trim each piece, translate the
        # internal key to the student-facing name, join with ", ".
        notes.append("weggelaat: " + ", ".join(
            _LABEL_MAP.get(x.strip(), x.strip()) for x in m.group(1).split(",")))
    m = re.search(r"repeated labels: (.+?)(?:;|$)", d)
    if m:
        notes.append("herhaal: " + ", ".join(
            _LABEL_MAP.get(x.strip(), x.strip()) for x in m.group(1).split(",")))
    base = ("Elke van die vyf resultate moet presies een keer vertoon word "
            "\u2014 niets word oorgeslaan of herhaal nie.")
    # Conditional expression inside the concatenation: append the
    # " (fragment; fragment)" tail only when there are fragments.
    return [base + (" (" + "; ".join(notes) + ")" if notes else "")]


@_msg("TS30")
def _ts30(row):
    """Purpose: no decimal or rounded values may appear in the output.

    Parameters: row (dict) - the TS30 row; "artefacts" lists the
        offending printed values.
    Returns: list of one line: at most the first three artefacts (bad[:3])
        in brackets, or the general integer-only rule when none are named.
    """
    bad = row.get("artefacts") or []
    if bad:
        # Slicing bad[:3] = the first three elements (like a substr of the
        # vector): a long list must not flood the feedback.
        return ["Desimale of afgeronde waardes verskyn in die uitvoer ("
               + ", ".join(bad[:3]) + "); alle resultate moet heelgetalle "
               "wees."]
    return ["Desimale of afgeronde waardes verskyn in die uitvoer; alle "
            "resultate moet heelgetalle wees."]


# --- defence tests: a failure zeroes the named rubric item (see
# DEFENCE_TESTS); each message below is fixed, agreed wording. -------------

@_msg("TS31")
def _ts31(row):
    """Purpose: the program must read exactly three numbers.

    Parameters: row (dict) - the TS31 defence row (message is fixed).
    Returns: list of one line: extra numbers after the third disturb the
        output — read A, B, C only and ignore the rest.
    """
    return ["Bykomende getalle n\u00e2 die derde getal versteur jou "
            "uitvoer \u2014 met A=6, B=4, C=5 moet presies dieselfde "
            "uitvoer verskyn met en sonder die bykomende getalle. Lees "
            "net drie getalle (A, B, C) en ignoreer die res."]


@_msg("TS33")
def _ts33(row):
    """Purpose: the input layout (all on one line or on three) must not matter.

    Parameters: row (dict) - the TS33 defence row (message is fixed).
    Returns: list of one line: identical output expected for both layouts.
    """
    return ["Die re\u00eblindeling van die invoer mag nie saak maak nie: "
            "met A=10, B=3, C=4 op een re\u00ebl \u00e9n op drie re\u00ebls "
            "moet presies dieselfde uitvoer verskyn."]


@_msg("TS34")
def _ts34(row):
    """Purpose: Som must not depend on the order of A, B and C.

    Parameters: row (dict) - the TS34 defence row (message is fixed).
    Returns: list of one line: Som 15 for both 6,4,5 and 5,6,4.
    """
    return ["Som mag nie van die volgorde afhang nie: met 6, 4, 5 \u00e9n met "
            "5, 6, 4 moet Som 15 wees."]


@_msg("TS35")
def _ts35(row):
    """Purpose: Produk must not depend on C (it is A*B only).

    Parameters: row (dict) - the TS35 defence row (message is fixed).
    Returns: list of one line: Produk 24 for C=5 and C=100 alike.
    """
    return ["Produk mag nie van C afhang nie: met A=6, B=4, C=5 \u00e9n met "
            "A=6, B=4, C=100 moet Produk 24 wees."]


@_msg("TS36")
def _ts36(row):
    """Purpose: the identity Deel antwoord x C + Modulus = Produk must hold.

    Parameters: row (dict) - the TS36 defence row; sub_item says which
        half failed ("R4b" = the quotient side, otherwise the modulus).
    Returns: list of one line naming the part that does not fit the rest
        of the calculation.
    """
    # Conditional expression (the C++ ternary): the named part depends on
    # which rubric item the defence row points at.
    which = ("Deel antwoord" if row["sub_item"] == "R4b" else "Modulus")
    # \u00d7 is the multiplication sign "×" used in the identity's wording.
    return ["Die verhouding Deel antwoord \u00d7 C + Modulus = Produk klop "
            "nie \u2014 die %s stem nie met die res van die berekening "
            "ooreen nie." % which]


@_msg("TS38")
def _ts38(row):
    """Purpose: the program stopped during execution on some input.

    Parameters: row (dict) - the TS38 row; "faults" lists the run faults
        as "vector: reason" strings (e.g. "V3: segfault").
    Returns: list of one line: the fault kinds (segfault, division by
        zero or hang) plus the inputs they occurred on, when known.
    """
    faults = row.get("faults") or []
    where = []          # the inputs (as "A=..., B=..., C=...") that faulted
    for f in faults:
        # str(f) then split(":")[0] = the part before the first ":" (the
        # vector name), .strip() trims whitespace. Negative index [0] is
        # just the first element here.
        name = str(f).split(":")[0].strip()
        if name in vc.VECTORS:       # `in` on a dict = key exists
            where.append(_in3(name))
    if where:
        # List every faulting input so the student can reproduce it.
        return ["Jou program het tydens uitvoering gestop (segmenteringsfout, "
                "deeling deur nul of ophang) met invoer: "
                + "; ".join(where) + "."]
    # Faults were recorded but none could be tied to a known input.
    return ["Jou program het tydens uitvoering gestop (segmenteringsfout, "
            "deeling deur nul of ophang)."]


@_msg("TS39")
def _ts39(row):
    """Purpose: the program must terminate with exit status 0.

    Parameters: row (dict) - the TS39 row (message is fixed).
    Returns: list of one line: a non-zero exit status was observed.
    """
    return ["Die program be\u00ebindig met 'n foutstatus; dit moet met status 0 "
            "eindig."]


# ---------------------------------------------------------------------------
# Flags -> observation notes (never deduct; shown in context)
# ---------------------------------------------------------------------------
# C++: a std::tuple<std::string, std::string> — a small 2-element tuple of
# the English details that mean "nothing worth reporting": a flag row whose
# detail equals one of these is hidden from the student.
_NO_FINDING = ("no suspicious integer sizing detected",
               "no stub/placeholder detected")


def flag_note(row):
    """Purpose: turn a flag row (an observation, never a deduction) into an
    Afrikaans note for the report, or None when there is nothing to say.

    Parameters: row (dict) - a flag row; "ts" selects the wording, "detail"
        supplies the English specifics quoted back (and decides between the
        two C=0 variants for TS38f and the three TS37 prompts).
    Returns: str or None - the note to print under the relevant checklist
        question, or None for a suppressed/empty finding (vpl_report then
        prints nothing for that row).
    """
    # Tuple unpacking on assignment: two names bound at once, like
    # auto [ts, detail] = ...;
    ts, detail = row["ts"], row.get("detail", "")
    # Nothing to report: TS32 is suppressed entirely, and the two
    # _NO_FINDING details mean the check actually passed.
    if ts == "TS32" or detail in _NO_FINDING:
        return None
    if ts == "TS06":
        # Suspicious data-declaration sizes: quote the marker's finding.
        return ("Waarneming vir die handeemer: data-deklarasies met verdagte "
                "groottes \u2014 " + detail + ".")
    if ts == "TS07":
        # Possible abandoned/stubbed program sections.
        return ("Waarneming vir die handeemer: moontlike onvolledige "
                "program \u2014 " + detail + ".")
    if ts == "TS38f":
        # Division by zero with C=0: an observation only — the assignment
        # does not ask for input validation, so it is never penalised.
        if "NOT penalised" in detail or "signal" in detail:
            return ("Waarneming (nie gestraf nie): met C=0 deel jou program "
                    "deur nul. Die opdrag verwag nie invoer-validasie nie, "
                    "dus word dit nie afgetrek nie.")
        return ("Waarneming (nie gestraf nie): jou program be\u00ebindig "
                "skoon met C=0.")
    if ts == "TS37":
        # One flag row, three different meanings: pick the prompt by the
        # phrase the test wrote into "detail".
        d = detail
        if "prompt/label wording" in d:
            return ("Waarneming: kontroleer die woorde van die etikette en "
                    "opskrifte in die transkrip hieronder (Afrikaanse "
                    "spelling, sinvolle prompts).")
        if "user-friendliness" in d:
            return ("Waarneming: beoordeel die algehele "
                    "gebruikersvriendelikheid in die transkrip hieronder "
                    "(re\u00ebls, konsekwentheid, waardes en hul betekenis).")
        if "no transcript" in d:
            return "Waarneming: geen uitvoer-transkrip beskikbaar nie."
        return None      # unknown TS37 wording: show nothing rather than guess
    return None          # any other flag id: no note


def skip_note(row):
    """Afrikaans informational line for a 'skip' defence row (D2 rule).

    A skip means the defence run crashed, timed out, or produced nothing
    — the property could NOT be examined, so nothing is deducted.  The
    note tells the student which probe input faulted (quoting probe
    inputs is agreed formative feedback) and never blames them for the
    property itself.  Internal ids stay out, per the vocabulary contract.

    Parameters: row (dict) - the skip row; "probe" names the input that
        faulted, "skip_reason" is "empty" when the run produced no output.
    Returns: str - one Afrikaans line; vpl_report renders it under the
        criterion the row belongs to, without any deduction.
    """
    # `or` default: use the row's probe text, else a generic phrase
    # ("the test input") so the sentence is never left with a blank.
    probe = row.get("probe") or "die toetsinvoer"
    if row.get("skip_reason") == "empty":
        # Produced nothing at all: nothing could be compared.
        return ("Nie bewys nie \u2014 die program het geen uitvoer gelewer "
                "om met %s te vergelyk nie." % probe)
    # Crashed or hung: the property itself stays unjudged either way.
    return ("Nie bewys nie \u2014 die program het gekras of nie voltooi met "
            "%s nie; hierdie eienskap kon nie nagegaan word nie." % probe)


def student_message(row):
    """Purpose: dispatch a row to its registered Afrikaans message function.

    Parameters: row (dict) - one test row; its "ts" key picks the function
        that @_msg(...) registered in _MSG.
    Returns: list of str - the message lines for this row; [] when the
        test has no message of its own, or when its function raised
        (the fallback line keeps the report complete instead of failing).
    """
    fn = _MSG.get(row["ts"])          # map lookup; None when unregistered
    if fn is None:
        return []
    try:
        return fn(row)                # call the stored function (std::function)
    except Exception:
        # Any bug in a message builder degrades to a neutral line —
        # the marker's marks are never lost to a formatting error.
        return ["Hierdie kriterium is nie volledig nie."]
