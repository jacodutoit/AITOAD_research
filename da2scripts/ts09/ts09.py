"""
TS09

Implementation Constraints

R9
"""

from framework.base import (
    TestScript
)

from framework.results import (
    print_json
)

from .ts09_1 import (
    run_test as ts09_1
)

from .ts09_2 import (
    run_test as ts09_2
)

from .ts09_3 import (
    run_test as ts09_3
)


def main():

    script = TestScript(
        "TS09",
        "R9"
    )

    script.add_result(
        ts09_1()
    )

    script.add_result(
        ts09_2()
    )

    script.add_result(
        ts09_3()
    )

    print_json(
        script.aggregate()
    )


if __name__ == "__main__":
    main()