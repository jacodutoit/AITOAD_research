"""
TS09.2

R9.2
No floating-point instructions used.
"""

from framework.results import (
    make_result
)

from framework.static_analysis import (
    contains_any_instruction
)


FLOATING_POINT_INSTRUCTIONS = [

    "fld",
    "fst",
    "fstp",

    "fadd",
    "fsub",
    "fmul",
    "fdiv",

    "movss",
    "movsd",

    "addss",
    "addsd",

    "subss",
    "subsd",

    "mulss",
    "mulsd",

    "divss",
    "divsd"
]


def run_test():

    try:

        with open(
            "prog.asm",
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as source:

            code = (
                source
                .read()
                .lower()
            )

    except Exception:

        return make_result(
            "TS09.2",
            "R9.2",
            "FAIL",
            0,
            2,
            {},
            {},
            "Unable to read source.",
            "Static analysis could not be performed.",
            ["M34"]
        )

    if not contains_any_instruction(
        code,
        FLOATING_POINT_INSTRUCTIONS
    ):

        return make_result(
            "TS09.2",
            "R9.2",
            "PASS",
            2,
            2,
            {},
            {},
            "No floating-point instructions detected.",
            "The solution uses integer arithmetic only.",
            []
        )

    return make_result(
        "TS09.2",
        "R9.2",
        "FAIL",
        0,
        2,
        {},
        {},
        "Floating-point instructions detected.",
        "Floating-point arithmetic is not permitted.",
        ["M34"]
    )
