"""
TS01 Script
Aggregates TS01.1, TS01.2 and TS01.3
"""

from framework.runner import initialise_test_suite

from framework.base import TestScript

from framework.results import (
    make_result,
    print_json
)

from .ts01_1 import run_test as ts01_1
from .ts01_2 import run_test as ts01_2
from .ts01_3 import run_test as ts01_3


def main():

    build = initialise_test_suite()

    if not build["success"]:

        aggregate = {
            "script_id": "TS01",
            "criterion": "R1",
            "result": "FAIL",
            "total_marks_awarded": 0,
            "total_marks_available": 10,
            "build_error": True,
            "error": build.get(
                "stderr",
                build.get(
                    "error",
                    "Unknown build error."
                )
            )
        }

        print_json(aggregate)
        return

    script = TestScript(
        script_id="TS01",
        criterion="R1"
    )

    script.add_result(
        ts01_1()
    )

    script.add_result(
        ts01_2()
    )

    script.add_result(
        ts01_3()
    )

    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()