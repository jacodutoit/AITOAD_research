"""
TS02.2
R2.2
Highest value must equal one of the input values.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.parsers import extract_integers


def run_test():

    inputs = [
        4,
        13,
        27,
        81,
        55
    ]

    stdin = (
        "5\n"
        "4\n"
        "13\n"
        "27\n"
        "81\n"
        "55\n"
    )

    result = run_program(
        stdin
    )

    if not result["success"]:

        return make_result(
            "TS02.2",
            "R2.2",
            "FAIL",
            0,
            2,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate maximum value.",
            ["M14", "M15", "M47"]
        )

    outputs = extract_integers(
        result["stdout"]
    )

    found = False

    for number in outputs:

        if number in inputs:
            if number == max(inputs):
                found = True

    if found:

        return make_result(
            "TS02.2",
            "R2.2",
            "PASS",
            2,
            2,
            {
                "highest": 81
            },
            {
                "highest_found": True
            },
            "Maximum value derived from input.",
            "Reported maximum corresponds to an entered mark.",
            []
        )

    return make_result(
        "TS02.2",
        "R2.2",
        "FAIL",
        0,
        2,
        {
            "highest": 81
        },
        {},
        "Maximum value invalid.",
        "Highest value does not appear to match the supplied marks.",
        ["M14", "M15", "M47"]
    )