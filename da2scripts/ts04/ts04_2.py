from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_status
from framework.testvectors import (
    V09,
    V10
)


def evaluate(input_data):

    result = run_program(
        input_data
    )

    if not result["success"]:
        return False

    return (
        extract_status(
            result["stdout"]
        ) == "average"
    )


def run_test():

    passed = 0

    if evaluate(V09["input"]):
        passed += 1

    if evaluate(V10["input"]):
        passed += 1

    marks = passed * 2

    if passed == 2:
        status = "PASS"
    elif passed == 1:
        status = "PARTIAL"
    else:
        status = "FAIL"

    return make_result(
        "TS04.2",
        "R4.2",
        status,
        marks,
        4,
        {
            "tests": 2
        },
        {
            "tests_passed": passed
        },
        "Average classification evaluated.",
        "Classification between 50 and 74 inclusive should be Average Performance.",
        ["M17", "M24"] if passed < 2 else []
    )