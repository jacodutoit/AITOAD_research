"""
TS08.2

R8.2
Output order.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.extractors import (
    validate_output_order
)

from framework.testvectors import V04


def run_test():

    result = run_program(
        V04["input"]
    )

    if not result["success"]:

        return make_result(
            "TS08.2",
            "R8.2",
            "FAIL",
            0,
            1,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate output ordering.",
            ["M27"]
        )

    if validate_output_order(
        result["stdout"]
    ):

        return make_result(
            "TS08.2",
            "R8.2",
            "PASS",
            1,
            1,
            {},
            {},
            "Output order correct.",
            "Output values appear in the prescribed sequence.",
            []
        )

    return make_result(
        "TS08.2",
        "R8.2",
        "FAIL",
        0,
        1,
        {},
        {},
        "Output order incorrect.",
        "Required output order was not followed.",
        ["M27"]
    )