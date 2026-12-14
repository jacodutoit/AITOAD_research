"""
TS06.4

R6.4
Input values contribute to calculations.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.testvectors import (
    V01,
    V04
)


def run_test():

    run_a = run_program(
        V01["input"]
    )

    run_b = run_program(
        V04["input"]
    )

    if (
        not run_a["success"]
        or not run_b["success"]
    ):

        return make_result(
            "TS06.4",
            "R6.4",
            "FAIL",
            0,
            2,
            {},
            {},
            "Execution failed.",
            "Unable to compare output behaviour.",
            ["M41", "M42", "M43"]
        )

    if (
        run_a["stdout"]
        !=
        run_b["stdout"]
    ):

        return make_result(
            "TS06.4",
            "R6.4",
            "PASS",
            2,
            2,
            {
                "output_changes": True
            },
            {
                "output_changes": True
            },
            "Input affects calculations.",
            "Changing marks changes the program output.",
            []
        )

    return make_result(
        "TS06.4",
        "R6.4",
        "FAIL",
        0,
        2,
        {
            "output_changes": True
        },
        {
            "output_changes": False
        },
        "Input has no effect.",
        "Program output should depend on supplied marks.",
        ["M41", "M42", "M43"]
    )