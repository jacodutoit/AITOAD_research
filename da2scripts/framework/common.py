import json
import subprocess

TIMEOUT = 5

def run_program(input_data):
    try:
        result = subprocess.run(
            ["./prog"],
            input=input_data,
            text=True,
            capture_output=True,
            timeout=TIMEOUT
        )

        return {
            "success": True,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "timeout": True,
            "stdout": "",
            "stderr": "timeout"
        }


def make_result(
        test_id,
        rubric_item,
        result,
        marks_awarded,
        marks_available,
        expected,
        actual,
        summary,
        explanation,
        misconceptions):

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
