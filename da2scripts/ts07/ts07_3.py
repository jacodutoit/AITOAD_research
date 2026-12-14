"""
TS07.3

R7.3
Correct integer truncation behaviour.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_integers

from framework.testvectors import (
    V15,
    V16
)


TESTS = [
    V15,
    V16
]


def run_test():

    passed = 0

    for vector in TESTS:

        result = run_program(
            vector["input"]
        )

        if not result["success"]:
            continue

        outputs = extract_integers(
            result["stdout"]
        )

        if vector["average"] in outputs:
            passed += 1

    marks = passed

    if passed == 2:
        status = "PASS"
    elif passed == 1:
        status = "PARTIAL"
    else:
        status = "FAIL"

    return make_result(
        "TS07.3",
        "R7.3",
        status,
        marks,
        2,
        {"tests": 2},
        {"tests_passed": passed},
        "Integer truncation evaluated.",
        "Expected truncated averages were found in the output.",
        ["M10"] if passed < 2 else []
    )