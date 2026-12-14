from framework.runner import run_program
from framework.results import make_result
from framework.extractors import count_status_messages


def run_test():

    result = run_program(
        "2\n75\n75\n"
    )

    if not result["success"]:

        return make_result(
            "TS04.4",
            "R4.4",
            "FAIL",
            0,
            2,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate classifications.",
            ["M22", "M48"]
        )

    output = result["stdout"]

    count = count_status_messages(
        output
    )

    if count == 1:

        return make_result(
            "TS04.4",
            "R4.4",
            "PASS",
            2,
            2,
            {"classifications": 1},
            {"classifications": 1},
            "Single classification displayed.",
            "Exactly one classification message was shown.",
            []
        )

    return make_result(
        "TS04.4",
        "R4.4",
        "FAIL",
        0,
        2,
        {"classifications": 1},
        {"classifications": count},
        "Multiple classifications detected.",
        "Only one performance classification may be displayed.",
        ["M22", "M48"]
    )