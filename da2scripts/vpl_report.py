#!/usr/bin/env python3

"""
DA2 VPL Report Generator

Runs all TS scripts, aggregates marks,
and emits VPL-compatible feedback.

Output format:

Comment :=>> ...
Comment :=>> ...
Grade :=>> N
"""

import json
import subprocess
import sys
import traceback

CRITERIA = {

    "R1": {"total": 15, "automated": 10, "human": 5},
    "R2": {"total": 10, "automated": 7,  "human": 3},
    "R3": {"total": 5,  "automated": 0,  "human": 5},
    "R4": {"total": 15, "automated": 15, "human": 0},
    "R5": {"total": 15, "automated": 12, "human": 3},
    "R6": {"total": 10, "automated": 10, "human": 0},
    "R7": {"total": 15, "automated": 14, "human": 1},
    "R8": {"total": 5,  "automated": 5,  "human": 0},
    "R9": {"total": 10, "automated": 9,  "human": 1}

}

SCRIPTS = [

    ("R1", "ts01.ts01"),
    ("R2", "ts02.ts02"),
    ("R3", "ts03.ts03"),
    ("R4", "ts04.ts04"),
    ("R5", "ts05.ts05"),
    ("R6", "ts06.ts06"),
    ("R7", "ts07.ts07"),
    ("R8", "ts08.ts08"),
    ("R9", "ts09.ts09")

]


AUTOMATED_MAX = 82
HUMAN_MAX = 18
TOTAL = 100


def run_script(module_name):

    try:

        result = subprocess.run(

            [
                "python3",
                "-m",
                module_name
            ],

            text=True,
            capture_output=True

        )

        if result.returncode != 0:

            return {

                "success": False,
                "module": module_name,
                "error": result.stderr.strip()
            }

        try:

            doc = json.loads(
                result.stdout
            )

        except Exception as e:

            return {

                "success": False,

                "module": module_name,

                "error":
                    (
                        f"JSON parse failed.\n"
                        f"STDOUT:\n{result.stdout[:1000]}\n"
                        f"STDERR:\n{result.stderr[:1000]}"
                    )
            }

        return {

            "success": True,

            "module": module_name,

            "doc": doc
        }

    except Exception as e:

        return {

            "success": False,
            "module": module_name,
            "error": str(e)
        }


def run_suite():

    return [

        run_script(
            module
        )

        for _, module in SCRIPTS

    ]


def aggregate(results):

    criteria = {}

    total_awarded = 0
    total_available = 0

    script_errors = []

    for item in results:

        if not item["success"]:

            script_errors.append(

                {

                    "module":
                        item["module"],

                    "error":
                        item["error"]
                }
            )

            continue

        doc = item["doc"]

        criterion = doc["criterion"]

        awarded = (
            doc.get(
                "total_marks_awarded",
                0
            )
            or 0
        )

        available = (
            doc.get(
                "total_marks_available",
                0
            )
            or 0
        )

        criteria[criterion] = {

            "awarded":
                awarded,

            "available":
                available,

            "result":
                doc["result"],

            "tests":
                doc.get(
                    "tests",
                    []
                )
        }

        total_awarded += awarded
        total_available += available

    return {

        "criteria":
            criteria,

        "awarded":
            total_awarded,

        "available":
            total_available,

        "script_errors":
            script_errors
    }


def render(agg):

    lines = []

    lines.append(
        "- DA2 Automated Assessment"
    )

    lines.append(
        "- Automated component: "
        f"{agg['awarded']}/{AUTOMATED_MAX}"
    )

    lines.append(
        "- Manual assessment: "
        f"{HUMAN_MAX} marks remaining"
    )

    lines.append("")

    lines.append(
        "- Criterion Results"
    )

    order = [

        "R1",
        "R2",
        "R3",
        "R4",
        "R5",
        "R6",
        "R7",
        "R8",
        "R9"

    ]

    for criterion in order:

        if criterion not in agg["criteria"]:
            continue

        item = agg["criteria"][
            criterion
        ]

        meta = CRITERIA.get(
            criterion,
            {}
        )

        human = meta.get(
            "human",
            0
        )

        if item["result"] == "HUMAN_REVIEW":

            lines.append(

                f"{criterion}: "
                f"Human review required "
                f"({human} marks)"

            )

        else:

            if human > 0:

                lines.append(

                    f"{criterion}: "
                    f"{item['awarded']}/"
                    f"{item['available']} automated "
                    f"({human} human marks remain) "
                    f"({item['result']})"

                )

            else:

                lines.append(

                    f"{criterion}: "
                    f"{item['awarded']}/"
                    f"{item['available']} "
                    f"({item['result']})"

                )


        for test in item.get(
            "tests",
            []
        ):

            if test.get(
                "result"
            ) == "PASS":

                continue

            feedback = test.get(
                "feedback",
                {}
            )

            summary = feedback.get(
                "summary"
            )

            if summary:

                lines.append(
                    f"  - {summary}"
                )

    if agg["script_errors"]:

        lines.append("")
        lines.append(
            "- Evaluation Warnings"
        )

        for err in agg[
            "script_errors"
        ]:

            lines.append(

                f"{err['module']}: "
                f"{err['error']}"

            )

    lines.append("")
    lines.append(
        "- Human Assessment Required"
    )

    lines.append(
        "R3 Conditional Branching"
    )

    lines.append(
        "R9 Assignment Constraints"
    )

    return lines


def grade_of(agg):

    grade = agg["awarded"]

    if grade < 0:
        grade = 0

    if grade > AUTOMATED_MAX:
        grade = AUTOMATED_MAX

    return str(
        round(grade, 1)
    ).rstrip(
        "0"
    ).rstrip(".")


def emit(lines, grade):

    for line in lines:

        print(
            "Comment :=>> "
            + str(line)
        )

    print(
        "Grade :=>> "
        + str(grade)
    )


def main():

    try:

        results = run_suite()

        agg = aggregate(
            results
        )

        lines = render(
            agg
        )

        grade = grade_of(
            agg
        )

        emit(
            lines,
            grade
        )

        return 0

    except Exception:

        print(
            "Comment :=>> "
            "The automated evaluation "
            "system failed."
        )

        print(
            "Comment :=>> "
            + traceback.format_exc()
        )

        print(
            "Grade :=>> 0"
        )

        return 1


if __name__ == "__main__":

    sys.exit(
        main()
    )