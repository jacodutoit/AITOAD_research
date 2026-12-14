"""
TS05.3

R5.3

Boundary test.
50 must be counted as a pass.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.extractors import get_passed
from framework.testvectors import V02


def run_test():

    stdin = V02["input"]

    result = run_program(
        stdin
    )

    if not result["success"]:

        return make_result(
            test_id="TS05.3",
            rubric_item="R5.3",
            result="FAIL",
            marks_awarded=0,
            marks_available=2,
            expected={
                "passes": 1
            },
            actual={},
            summary="Execution failed.",
            explanation="Unable to evaluate pass boundary behaviour.",
            misconceptions=[
                "M17",
                "M24"
            ]
        )

    actual = get_passed(
        result["stdout"]
    )

    if actual == 1:

        return make_result(
            test_id="TS05.3",
            rubric_item="R5.3",
            result="PASS",
            marks_awarded=2,
            marks_available=2,
            expected={
                "passes": 1
            },
            actual={
                "passes": actual
            },
            summary="Boundary value handled correctly.",
            explanation="A mark of exactly 50 was counted as a pass.",
            misconceptions=[]
        )

    return make_result(
        test_id="TS05.3",
        rubric_item="R5.3",
        result="FAIL",
        marks_awarded=0,
        marks_available=2,
        expected={
            "passes": 1
        },
        actual={
            "passes": actual
        },
        summary="Boundary value handled incorrectly.",
        explanation="A mark of exactly 50 must be counted as a pass.",
        misconceptions=[
            "M17",
            "M24"
        ]
    )