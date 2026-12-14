"""
TS06.1

R6.1
Accept valid mark values.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.testvectors import V04


def run_test():

    result = run_program(
        V04["input"]
    )

    if result["success"]:

        return make_result(
            "TS06.1",
            "R6.1",
            "PASS",
            2,
            2,
            {
                "valid_marks": True
            },
            {
                "valid_marks": True
            },
            "Valid marks accepted.",
            "The program successfully processed valid marks.",
            []
        )

    return make_result(
        "TS06.1",
        "R6.1",
        "FAIL",
        0,
        2,
        {
            "valid_marks": True
        },
        {},
        "Valid marks rejected.",
        "The program could not process valid mark values.",
        []
    )