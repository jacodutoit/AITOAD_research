"""
TS01.2
R1.2
Reject invalid student counts.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.testvectors import (
    V17,
    V18
)

def run_test():

    score = 0

    zero_case = run_program(
        V17["input"]
    )

    negative_case = run_program(
        V18["input"]
    )

    zero_rejected = (
        not zero_case["success"]
        or zero_case.get("timeout", False)
    )

    negative_rejected = (
        not negative_case["success"]
        or negative_case.get("timeout", False)
    )

    if zero_rejected:
        score += 1

    if negative_rejected:
        score += 1

    if score == 2:
        result = "PASS"
    elif score == 1:
        result = "PARTIAL"
    else:
        result = "FAIL"

    return make_result(
        test_id="TS01.2",
        rubric_item="R1.2",
        result=result,
        marks_awarded=score,
        marks_available=2,
        expected={
            "zero": "rejected",
            "negative": "rejected"
        },
        actual={
            "zero": "rejected" if zero_rejected else "accepted",
            "negative": "rejected" if negative_rejected else "accepted"
        },
        summary="Validation of student count completed.",
        explanation="The program should reject zero and negative student counts.",
        misconceptions=["M04"] if score < 2 else []
    )