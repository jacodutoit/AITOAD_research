"""
TS09.1

R9.1
Program assembles and links successfully.
"""

from framework.build import (
    build_submission
)

from framework.results import (
    make_result
)


def run_test():

    build = build_submission(
        force_rebuild=True
    )

    if build["success"]:

        return make_result(
            "TS09.1",
            "R9.1",
            "PASS",
            3,
            3,
            {
                "build": "success"
            },
            {
                "build": "success"
            },
            "Build successful.",
            "The submission assembled and linked successfully.",
            []
        )

    if "stderr" in build:
        error_message = str(
            build["stderr"]
        )
    elif "error" in build:
        error_message = str(
            build["error"]
        )
    else:
        error_message = (
            "Unknown build failure."
        )

    return make_result(
        "TS09.1",
        "R9.1",
        "FAIL",
        0,
        3,
        {
            "build": "success"
        },
        {
            "build": "failed"
        },
        "Build failed.",
        error_message,
        []
    )