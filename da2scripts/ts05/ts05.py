"""
TS05

Category Counting

R5
"""

from framework.runner import initialise_test_suite

from framework.base import TestScript

from framework.results import print_json

from .ts05_1 import run_test as ts05_1
from .ts05_2 import run_test as ts05_2
from .ts05_3 import run_test as ts05_3


def main():

    build = initialise_test_suite()

    if not build["success"]:

        print_json(
            {
                "script_id": "TS05",
                "criterion": "R5",
                "result": "FAIL",
                "total_marks_awarded": 0,
                "total_marks_available": 12,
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
        "TS05",
        "R5"
    )

    script.add_result(
        ts05_1()
    )

    script.add_result(
        ts05_2()
    )

    script.add_result(
        ts05_3()
    )

    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()