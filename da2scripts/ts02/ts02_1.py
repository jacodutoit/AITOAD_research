"""
TS02.1
R2.1
Maximum remains correct regardless of position.
"""

from framework.runner import run_program
from framework.results import make_result
from framework.parsers import extract_integers


def run_case(input_text, expected):

    result = run_program(
        input_text
    )

    if not result["success"]:
        return False

    numbers = extract_integers(
        result["stdout"]
    )

    return expected in numbers


def run_test():

    passed = 0

    cases = [

        (
            "4\n100\n50\n40\n30\n",
            100
        ),

        (
            "4\n30\n40\n50\n100\n",
            100
        ),

        (
            "4\n90\n90\n90\n90\n",
            90
        )

    ]

    for case in cases:

        if run_case(
            case[0],
            case[1]
        ):
            passed += 1

    marks = passed

    if passed == 3:
        result = "PASS"
    elif passed > 0:
        result = "PARTIAL"
    else:
        result = "FAIL"

    return make_result(
        test_id="TS02.1",
        rubric_item="R2.1",
        result=result,
        marks_awarded=marks,
        marks_available=3,
        expected={
            "all_cases_pass": True
        },
        actual={
            "cases_passed": passed
        },
        summary="Maximum position test completed.",
        explanation="The highest value should be reported correctly regardless of position.",
        misconceptions=[
            "M12",
            "M13"
        ] if passed < 3 else []
    )