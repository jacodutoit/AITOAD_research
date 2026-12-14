"""
TS06.3

R6.3
Reject marks above 100.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.testvectors import V20


def run_test():

    result = run_program(
        V20["input"]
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
            "TS06.3",
            "R6.3",
            "PASS",
            2,
            2,
            {
                "mark": 101
            },
            {
                "rejected": True
            },
            "Invalid mark rejected.",
            "Marks greater than 100 are not accepted.",
            []
        )

    return make_result(
        "TS06.3",
        "R6.3",
        "FAIL",
        0,
        2,
        {
            "mark": 101
        },
        {
            "rejected": False
        },
        "Invalid mark accepted.",
        "Marks greater than 100 should be rejected.",
        ["M06"]
    )