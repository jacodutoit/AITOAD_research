"""
TS08.1

R8.1
All required outputs displayed.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.extractors import (
    get_total,
    get_average,
    get_highest,
    get_passed,
    get_failed,
    extract_status
)

from framework.testvectors import V04


def run_test():

    result = run_program(
        V04["input"]
    )

    if not result["success"]:

        return make_result(
            "TS08.1",
            "R8.1",
            "FAIL",
            0,
            2,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate required outputs.",
            ["M44", "M54"]
        )

    output = result["stdout"]

    present = [

        get_total(output) is not None,
        get_average(output) is not None,
        get_highest(output) is not None,
        get_passed(output) is not None,
        get_failed(output) is not None,
        extract_status(output) is not None

    ]

    count = sum(present)

    if count == 6:

        return make_result(
            "TS08.1",
            "R8.1",
            "PASS",
            2,
            2,
            {"outputs": 6},
            {"outputs": 6},
            "All required outputs displayed.",
            "Program displays all required result values.",
            []
        )

    marks = 1 if count >= 4 else 0

    status = (
        "PARTIAL"
        if marks > 0
        else "FAIL"
    )

    return make_result(
        "TS08.1",
        "R8.1",
        status,
        marks,
        2,
        {"outputs": 6},
        {"outputs": count},
        "Missing output values.",
        "One or more required outputs are missing.",
        ["M44", "M54"]
    )