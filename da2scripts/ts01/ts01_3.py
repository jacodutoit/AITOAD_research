"""
TS01.3
R1.3
Verify repetition behaviour.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.testvectors import (
    V01,
    V04
)


def run_test():

    run_a = run_program(
        V01["input"]
    )

    run_b = run_program(
        V04["input"]
    )

    if not run_a["success"]:

        return make_result(
            test_id="TS01.3",
            rubric_item="R1.3",
            result="FAIL",
            marks_awarded=0,
            marks_available=6,
            expected={
                "n": 1
            },
            actual={},
            summary="Execution failed.",
            explanation="Unable to verify repetition behaviour.",
            misconceptions=["M01"]
        )

    if not run_b["success"]:

        return make_result(
            test_id="TS01.3",
            rubric_item="R1.3",
            result="FAIL",
            marks_awarded=0,
            marks_available=6,
            expected={
                "n": 4
            },
            actual={},
            summary="Execution failed.",
            explanation="Unable to verify repetition behaviour.",
            misconceptions=["M01"]
        )

    if run_a["stdout"] == run_b["stdout"]:

        return make_result(
            test_id="TS01.3",
            rubric_item="R1.3",
            result="FAIL",
            marks_awarded=0,
            marks_available=6,
            expected={
                "outputs_differ": True
            },
            actual={
                "outputs_differ": False
            },
            summary="n had no observable effect.",
            explanation="Changing the number of students should affect program behaviour and outputs.",
            misconceptions=["M01"]
        )

    return make_result(
        test_id="TS01.3",
        rubric_item="R1.3",
        result="PASS",
        marks_awarded=6,
        marks_available=6,
        expected={
            "outputs_differ": True
        },
        actual={
            "outputs_differ": True
        },
        summary="Repetition behaviour appears correct.",
        explanation="Program output changes when n changes.",
        misconceptions=[]
    )