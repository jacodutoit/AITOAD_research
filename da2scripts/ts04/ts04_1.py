from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_status
from framework.testvectors import V08


def run_test():

    result = run_program(
        V08["input"]
    )

    if not result["success"]:

        return make_result(
            "TS04.1",
            "R4.1",
            "FAIL",
            0,
            3,
            {"status": "poor"},
            {},
            "Execution failed.",
            "Unable to evaluate classification.",
            ["M17", "M24"]
        )

    actual = extract_status(
        result["stdout"]
    )

    if actual == "poor":

        return make_result(
            "TS04.1",
            "R4.1",
            "PASS",
            3,
            3,
            {"status": "poor"},
            {"status": actual},
            "Poor classification correct.",
            "Average below 50 classified correctly.",
            []
        )

    return make_result(
        "TS04.1",
        "R4.1",
        "FAIL",
        0,
        3,
        {"status": "poor"},
        {"status": actual},
        "Incorrect poor classification.",
        "Average below 50 should produce Poor Performance.",
        ["M17", "M24"]
    )
