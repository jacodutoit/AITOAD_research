"""
TS06

Input Processing

R6
"""

from framework.runner import initialise_test_suite

from framework.base import TestScript

from framework.results import print_json

from .ts06_1 import run_test as ts06_1
from .ts06_2 import run_test as ts06_2
from .ts06_3 import run_test as ts06_3
from .ts06_4 import run_test as ts06_4
from .ts06_5 import run_test as ts06_5


def main():

    build = initialise_test_suite()

    if not build["success"]:

        print_json(
            {
                "script_id": "TS06",
                "criterion": "R6",
                "result": "FAIL",
                "total_marks_awarded": 0,
                "total_marks_available": 10,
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
        "TS06",
        "R6"
    )

    script.add_result(ts06_1())
    script.add_result(ts06_2())
    script.add_result(ts06_3())
    script.add_result(ts06_4())
    script.add_result(ts06_5())


    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()