"""
TS06.5

R6.5
Process arbitrary inputs.
"""

from framework.runner import run_program
from framework.results import make_result


def run_test():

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

    if result["success"]:

        return make_result(
            "TS06.5",
            "R6.5",
            "PASS",
            2,
            2,
            {
                "arbitrary_input": True
            },
            {
                "arbitrary_input": True
            },
            "Arbitrary inputs processed.",
            "The program does not appear to rely on fixed example values.",
            []
        )

    return make_result(
        "TS06.5",
        "R6.5",
        "FAIL",
        0,
        2,
        {
            "arbitrary_input": True
        },
        {},
        "Arbitrary inputs failed.",
        "Program may rely on hard-coded values.",
        ["M41", "M43"]
    )