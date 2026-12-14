from framework.runner import run_program
from framework.results import make_result
from framework.extractors import extract_status
from framework.testvectors import (
    V08,
    V11
)

def run_test():

    a = run_program(
        V08["input"]
    )

    b = run_program(
        V11["input"]
    )

    if (
        not a["success"]
        or not b["success"]
    ):

        return make_result(
            "TS04.5",
            "R4.5",
            "FAIL",
            0,
            1,
            {},
            {},
            "Execution failed.",
            "Unable to verify classification changes.",
            ["M21"]
        )

    status_a = extract_status(
        a["stdout"]
    )

    status_b = extract_status(
        b["stdout"]
    )

    if status_a != status_b:

        return make_result(
            "TS04.5",
            "R4.5",
            "PASS",
            1,
            1,
            {},
            {},
            "Classification changes correctly.",
            "Different averages produced different classifications.",
            []
        )

    return make_result(
        "TS04.5",
        "R4.5",
        "FAIL",
        0,
        1,
        {},
        {},
        "Classification did not change.",
        "Different averages should produce different classifications.",
        ["M21"]
    )