"""
TS09.3

R9.3
No user-defined procedures.
"""

from framework.results import (
    make_result
)

from framework.static_analysis import (
    find_labels
)


ALLOWED_LABELS = {

    "_start",

    ".punte",
    ".gaanAan",
    ".presBerekening",
    ".druip",
    ".uitvoer",
    ".swak",
    ".gem",
    ".goed",
    ".eindig"

}


def run_test():

    try:

        with open(
            "prog.asm",
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as source:

            code = source.read()

    except Exception:

        return make_result(
            "TS09.3",
            "R9.3",
            "FAIL",
            0,
            2,
            {},
            {},
            "Unable to read source.",
            "Static analysis failed.",
            ["M33"]
        )

    lower = code.lower()

    if "call " in lower:

        return make_result(
            "TS09.3",
            "R9.3",
            "FAIL",
            0,
            2,
            {},
            {},
            "Procedure invocation detected.",
            "User-defined procedures are not permitted.",
            ["M33"]
        )

    labels = find_labels(
        code
    )

    unexpected = []

    for label in labels:

        if label.startswith("."):
            continue

        if label not in ALLOWED_LABELS:

            unexpected.append(
                label
            )

    if unexpected:

        return make_result(
            "TS09.3",
            "R9.3",
            "FAIL",
            0,
            2,
            {},
            {
                "labels":
                    unexpected
            },
            "Potential procedures detected.",
            "Unexpected labels suggest user-defined procedures.",
            ["M33"]
        )

    return make_result(
        "TS09.3",
        "R9.3",
        "PASS",
        2,
        2,
        {},
        {},
        "No procedures detected.",
        "Submission appears to use a single control-flow structure.",
        []
    )