"""
TS02 Script
R2
"""

from framework.runner import initialise_test_suite

from framework.base import TestScript

from framework.results import print_json

from .ts02_1 import run_test as ts02_1
from .ts02_2 import run_test as ts02_2
from .ts02_3 import run_test as ts02_3


def main():

    build = initialise_test_suite()

    if not build["success"]:

        print_json(
            {
                "script_id": "TS02",
                "criterion": "R2",
                "result": "FAIL",
                "total_marks_awarded": 0,
                "total_marks_available": 7,
                "build_error": True,
                "error":
                    build.get(
                        "stderr",
                        build.get(
                            "error",
                            "Unknown build error."
                        )
                    )
            }
        )

        return

    script = TestScript(
        "TS02",
        "R2"
    )

    script.add_result(
        ts02_1()
    )

    script.add_result(
        ts02_2()
    )

    script.add_result(
        ts02_3()
    )

    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()