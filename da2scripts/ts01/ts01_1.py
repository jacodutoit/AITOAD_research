"""
TS01.1
R1.1
Accept a valid positive student count.
"""

from framework.runner import run_program
from framework.results import make_result


def run_test():

    from framework.testvectors import V01

    execution = run_program(
        V01["input"]
    )

    if not execution["success"]:

        return make_result(
            test_id="TS01.1",
            rubric_item="R1.1",
            result="FAIL",
            marks_awarded=0,
            marks_available=2,
            expected={
                "n": 1
            },
            actual={},
            summary="Program failed to execute.",
            explanation="The program did not successfully process a valid student count.",
            misconceptions=[]
        )

    return make_result(
        test_id="TS01.1",
        rubric_item="R1.1",
        result="PASS",
        marks_awarded=2,
        marks_available=2,
        expected={
            "n": 1
        },
        actual={
            "execution": "continued"
        },
        summary="Valid student count accepted.",
        explanation="The program accepted a positive value and continued execution.",
        misconceptions=[]
    )