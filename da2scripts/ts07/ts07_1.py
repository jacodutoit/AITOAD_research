"""
TS07.1

R7.1
Correct total calculation.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_integers

from framework.testvectors import (
    V01,
    V04,
    V05
)


TESTS = [
    V01,
    V04,
    V05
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

        if vector["total"] in outputs:
            passed += 1

    marks = round(
        passed / len(TESTS) * 5
    )

    if passed == len(TESTS):
        status = "PASS"
    elif passed > 0:
        status = "PARTIAL"
    else:
        status = "FAIL"

    return make_result(
        "TS07.1",
        "R7.1",
        status,
        marks,
        5,
        {"tests": len(TESTS)},
        {"tests_passed": passed},
        "Total calculation evaluated.",
        "Expected totals were found in program output.",
        ["M07", "M08"] if passed < len(TESTS) else []
    )