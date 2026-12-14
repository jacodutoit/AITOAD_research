"""
JSON result generation helpers.
"""

import json

def script_score(doc):

    return (
        doc["total_marks_awarded"],
        doc["total_marks_available"]
    )

def make_result(
    test_id,
    rubric_item,
    result,
    marks_awarded,
    marks_available,
    expected=None,
    actual=None,
    summary="",
    explanation="",
    misconceptions=None
):

    if expected is None:
        expected = {}

    if actual is None:
        actual = {}

    if misconceptions is None:
        misconceptions = []

    return {
        "test_id": test_id,
        "rubric_item": rubric_item,
        "result": result,
        "marks_awarded": marks_awarded,
        "marks_available": marks_available,
        "expected": expected,
        "actual": actual,
        "feedback": {
            "summary": summary,
            "explanation": explanation,
            "misconceptions": misconceptions
        }
    }


def print_json(result):
    print(json.dumps(result, indent=4))


def aggregate_script(script_id, criterion, results):

    total_awarded = sum(
        r["marks_awarded"] for r in results
    )

    total_available = sum(
        r["marks_available"] for r in results
    )

    if total_awarded == total_available:
        status = "PASS"
    elif total_awarded == 0:
        status = "FAIL"
    else:
        status = "PARTIAL"

    return {
        "script_id": script_id,
        "criterion": criterion,
        "tests": results,
        "total_marks_awarded": total_awarded,
        "total_marks_available": total_available,
        "result": status
    }