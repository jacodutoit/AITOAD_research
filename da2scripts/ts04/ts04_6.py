from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_status


def run_test():

    result = run_program(
        "4\n0\n100\n0\n100\n"
    )

    if not result["success"]:

        return make_result(
            "TS04.6",
            "R4.6",
            "FAIL",
            0,
            2,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate classification.",
            ["M49"]
        )

    actual = extract_status(
        result["stdout"]
    )

    if actual == "average":

        return make_result(
            "TS04.6",
            "R4.6",
            "PASS",
            2,
            2,
            {"status": "average"},
            {"status": actual},
            "Classification based on average.",
            "Overall average dictates the classification.",
            []
        )

    return make_result(
        "TS04.6",
        "R4.6",
        "FAIL",
        0,
        2,
        {"status": "average"},
        {"status": actual},
        "Classification appears based on individual marks.",
        "Performance classification should use class average rather than individual scores.",
        ["M49"]
    )