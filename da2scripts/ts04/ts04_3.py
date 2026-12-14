from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_status


def run_test():

    result = run_program(
        "2\n75\n75\n"
    )

    if not result["success"]:

        return make_result(
            "TS04.3",
            "R4.3",
            "FAIL",
            0,
            3,
            {"status": "excellent"},
            {},
            "Execution failed.",
            "Unable to evaluate classification.",
            ["M17", "M24"]
        )

    actual = extract_status(
        result["stdout"]
    )

    if actual == "excellent":

        return make_result(
            "TS04.3",
            "R4.3",
            "PASS",
            3,
            3,
            {"status": "excellent"},
            {"status": actual},
            "Excellent classification correct.",
            "Average 75 or greater classified correctly.",
            []
        )

    return make_result(
        "TS04.3",
        "R4.3",
        "FAIL",
        0,
        3,
        {"status": "excellent"},
        {"status": actual},
        "Incorrect excellent classification.",
        "Average 75 or greater should produce Excellent Performance.",
        ["M17", "M24"]
    )