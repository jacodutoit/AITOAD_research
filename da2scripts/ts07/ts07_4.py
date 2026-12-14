"""
TS07.4

R7.4
Division remainder not used as the average.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_integers

from framework.testvectors import V15


def run_test():

    result = run_program(
        V15["input"]
    )

    if not result["success"]:

        return make_result(
            "TS07.4",
            "R7.4",
            "FAIL",
            0,
            1,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate integer division.",
            ["M11"]
        )

    outputs = extract_integers(
        result["stdout"]
    )

    quotient = V15["average"]  # 50

    if quotient in outputs:

        return make_result(
            "TS07.4",
            "R7.4",
            "PASS",
            1,
            1,
            {"average": quotient},
            {"average_found": quotient},
            "Remainder ignored correctly.",
            "Expected quotient value found in output.",
            []
        )

    return make_result(
        "TS07.4",
        "R7.4",
        "FAIL",
        0,
        1,
        {"average": quotient},
        {"numbers": outputs},
        "Incorrect division behaviour.",
        "Expected quotient was not found in output.",
        ["M11"]
    )