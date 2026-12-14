"""
TS08.4

R8.4
Status appears last.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.extractors import (
    output_lines
)

from framework.invariants import (
    status_last_line
)

from framework.testvectors import V04


def run_test():

    result = run_program(
        V04["input"]
    )

    if not result["success"]:

        return make_result(
            "TS08.4",
            "R8.4",
            "FAIL",
            0,
            1,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate output order.",
            ["M29"]
        )

    lines = output_lines(
        result["stdout"]
    )

    if status_last_line(
        lines
    ):

        return make_result(
            "TS08.4",
            "R8.4",
            "PASS",
            1,
            1,
            {},
            {},
            "Status appears last.",
            "Performance classification is the final output.",
            []
        )

    return make_result(
        "TS08.4",
        "R8.4",
        "FAIL",
        0,
        1,
        {},
        {},
        "Status not last.",
        "Performance classification should appear after all statistics.",
        ["M29"]
    )