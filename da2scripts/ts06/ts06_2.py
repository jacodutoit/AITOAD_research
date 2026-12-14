"""
TS06.2

R6.2
Reject marks below zero.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.testvectors import V19


def run_test():

    result = run_program(
        V19["input"]
    )

    rejected = (
        not result["success"]
        or result.get(
            "timeout",
            False
        )
    )

    if rejected:

        return make_result(
            "TS06.2",
            "R6.2",
            "PASS",
            2,
            2,
            {
                "mark": -1
            },
            {
                "rejected": True
            },
            "Invalid mark rejected.",
            "Marks less than zero are not accepted.",
            []
        )

    return make_result(
        "TS06.2",
        "R6.2",
        "FAIL",
        0,
        2,
        {
            "mark": -1
        },
        {
            "rejected": False
        },
        "Invalid mark accepted.",
        "Marks below zero should be rejected.",
        ["M06"]
    )
