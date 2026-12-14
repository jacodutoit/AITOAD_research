from framework.runner import initialise_test_suite

from framework.base import TestScript

from framework.results import print_json

from .ts07_1 import run_test as ts07_1
from .ts07_2 import run_test as ts07_2
from .ts07_3 import run_test as ts07_3
from .ts07_4 import run_test as ts07_4
from .ts07_5 import run_test as ts07_5


def main():

    build = initialise_test_suite()

    if not build["success"]:

        print_json(
            {
                "script_id": "TS07",
                "criterion": "R7",
                "result": "FAIL",
                "total_marks_awarded": 0,
                "total_marks_available": 14,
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
        "TS07",
        "R7"
    )

    script.add_result(ts07_1())
    script.add_result(ts07_2())
    script.add_result(ts07_3())
    script.add_result(ts07_4())
    script.add_result(ts07_5())

    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()