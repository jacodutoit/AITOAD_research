"""
TS08

Structured Output

R8
"""

from framework.runner import initialise_test_suite

from framework.base import TestScript

from framework.results import print_json

from .ts08_1 import run_test as ts08_1
from .ts08_2 import run_test as ts08_2
from .ts08_3 import run_test as ts08_3
from .ts08_4 import run_test as ts08_4


def main():

    build = initialise_test_suite()

    if not build["success"]:

        print_json(
            {
                "script_id": "TS08",
                "criterion": "R8",
                "result": "FAIL",
                "total_marks_awarded": 0,
                "total_marks_available": 5,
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
        "TS08",
        "R8"
    )

    script.add_result(ts08_1())
    script.add_result(ts08_2())
    script.add_result(ts08_3())
    script.add_result(ts08_4())

    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()