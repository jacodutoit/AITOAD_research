"""
TS07.5

R7.5
Uses integer division instruction.
"""

from framework.results import make_result
from framework.static_analysis import (
    contains_instruction
)


def run_test():

    try:

        with open(
            "prog.asm",
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as source:

            code = source.read().lower()

    except Exception:

        return make_result(
            "TS07.5",
            "R7.5",
            "FAIL",
            0,
            1,
            {},
            {},
            "Unable to read source.",
            "Static analysis could not be performed.",
            []
        )

    if (
        contains_instruction(
            code,
            "div"
        )
        or
        contains_instruction(
            code,
            "idiv"
        )
    ):

        return make_result(
            "TS07.5",
            "R7.5",
            "PASS",
            1,
            1,
            {},
            {},
            "Division instruction found.",
            "Source code contains DIV or IDIV.",
            []
        )

    return make_result(
        "TS07.5",
        "R7.5",
        "FAIL",
        0,
        1,
        {},
        {},
        "Division instruction missing.",
        "Average calculation should use DIV or IDIV.",
        []
    )