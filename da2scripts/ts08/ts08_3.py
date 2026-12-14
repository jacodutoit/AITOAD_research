"""
TS08.3

R8.3
Output labels.
"""

from framework.runner import run_program
from framework.results import make_result

from framework.extractors import (
    validate_output_labels
)

from framework.testvectors import V04


def run_test():

    result = run_program(
        V04["input"]
    )

    if not result["success"]:

        return make_result(
            "TS08.3",
            "R8.3",
            "FAIL",
            0,
            1,
            {},
            {},
            "Execution failed.",
            "Unable to evaluate labels.",
            []
        )

    labels = validate_output_labels(
        result["stdout"]
    )

    if all(labels.values()):

        return make_result(
            "TS08.3",
            "R8.3",
            "PASS",
            1,
            1,
            {},
            labels,
            "Labels present.",
            "All outputs are clearly labelled.",
            []
        )

    return make_result(
        "TS08.3",
        "R8.3",
        "FAIL",
        0,
        1,
        {},
        labels,
        "Labels missing.",
        "Output values should be accompanied by descriptive labels.",
        []
    )