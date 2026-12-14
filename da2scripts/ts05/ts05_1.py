"""
TS05.1

R5.1
Correct pass count.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.extractors import get_passed
from framework.testvectors import V04


def run_test():

    stdin = V04["input"]

    expected_passes = V04["passed"]

    result = run_program(
        stdin
    )

    if not result["success"]:

        return make_result(
            test_id="TS05.1",
            rubric_item="R5.1",
            result="FAIL",
            marks_awarded=0,
            marks_available=5,
            expected={
                "passed": expected_passes
            },
            actual={},
            summary="Execution failed.",
            explanation="Unable to verify pass counts.",
            misconceptions=["M16"]
        )

    actual_passes = get_passed(
        result["stdout"]
    )

    if actual_passes == expected_passes:

        return make_result(
            test_id="TS05.1",
            rubric_item="R5.1",
            result="PASS",
            marks_awarded=5,
            marks_available=5,
            expected={
                "passed": expected_passes
            },
            actual={
                "passed": actual_passes
            },
            summary="Pass count correct.",
            explanation="Students with marks of 50 and above were counted correctly.",
            misconceptions=[]
        )

    return make_result(
        test_id="TS05.1",
        rubric_item="R5.1",
        result="FAIL",
        marks_awarded=0,
        marks_available=5,
        expected={
            "passed": expected_passes
        },
        actual={
            "passed": actual_passes
        },
        summary="Incorrect pass count.",
        explanation="The program did not correctly count students scoring 50 or greater.",
        misconceptions=["M16"]
    )