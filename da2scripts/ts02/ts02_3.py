"""
TS02.3
R2.3
Maximum must be valid.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.parsers import extract_integers


def run_test():

    stdin = (
        "5\n"
        "12\n"
        "55\n"
        "68\n"
        "22\n"
        "10\n"
    )

    result = run_program(
        stdin
    )

    if not result["success"]:

        return make_result(
            "TS02.3",
            "R2.3",
            "FAIL",
            0,
            2,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate maximum value.",
            ["M14", "M38"]
        )

    output_values = extract_integers(
        result["stdout"]
    )

    valid_max = 68

    if valid_max in output_values:

        return make_result(
            "TS02.3",
            "R2.3",
            "PASS",
            2,
            2,
            {
                "minimum_expected": 68
            },
            {
                "found": 68
            },
            "Valid maximum detected.",
            "Reported highest value is consistent with the supplied data.",
            []
        )

    return make_result(
        "TS02.3",
        "R2.3",
        "FAIL",
        0,
        2,
        {
            "minimum_expected": 68
        },
        {
            "output_values": output_values
        },
        "Invalid maximum reported.",
        "Highest value should be greater than or equal to every entered mark.",
        ["M14", "M38"]
    )