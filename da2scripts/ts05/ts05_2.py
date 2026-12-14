"""
TS05.2

R5.2
Correct fail count.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.extractors import get_failed
from framework.testvectors import V04


def run_test():

    stdin = V04["input"]

    expected_fails = V04["failed"]

    result = run_program(
        stdin
    )

    if not result["success"]:

        return make_result(
            test_id="TS05.2",
            rubric_item="R5.2",
            result="FAIL",
            marks_awarded=0,
            marks_available=5,
            expected={
                "failed": expected_fails
            },
            actual={},
            summary="Execution failed.",
            explanation="Unable to verify fail counts.",
            misconceptions=["M16"]
        )

    actual_fails = get_failed(
        result["stdout"]
    )

    if actual_fails == expected_fails:

        return make_result(
            test_id="TS05.2",
            rubric_item="R5.2",
            result="PASS",
            marks_awarded=5,
            marks_available=5,
            expected={
                "failed": expected_fails
            },
            actual={
                "failed": actual_fails
            },
            summary="Fail count correct.",
            explanation="Students scoring below 50 were counted correctly.",
            misconceptions=[]
        )

    return make_result(
        test_id="TS05.2",
        rubric_item="R5.2",
        result="FAIL",
        marks_awarded=0,
        marks_available=5,
        expected={
            "failed": expected_fails
        },
        actual={
            "failed": actual_fails
        },
        summary="Incorrect fail count.",
        explanation="The program did not correctly count students scoring below 50.",
        misconceptions=["M16"]
    )