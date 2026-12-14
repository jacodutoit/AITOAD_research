from framework.runner import initialise_test_suite
from framework.base import TestScript
from framework.results import print_json

from .ts04_1 import run_test as ts04_1
from .ts04_2 import run_test as ts04_2
from .ts04_3 import run_test as ts04_3
from .ts04_4 import run_test as ts04_4
from .ts04_5 import run_test as ts04_5
from .ts04_6 import run_test as ts04_6


def main():

    build = initialise_test_suite()

    if not build["success"]:

        print_json({
            "script_id": "TS04",
            "criterion": "R4",
            "result": "FAIL",
            "total_marks_awarded": 0,
            "total_marks_available": 15,
            "build_error": True,
            "error": build.get(
                "stderr",
                "Build failed."
            )
        })
        return

    script = TestScript(
        "TS04",
        "R4"
    )

    script.add_result(ts04_1())
    script.add_result(ts04_2())
    script.add_result(ts04_3())
    script.add_result(ts04_4())
    script.add_result(ts04_5())
    script.add_result(ts04_6())

    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()