from framework.human_review import create_human_review
from framework.results import print_json


def main():

    print_json(
        create_human_review(
            script_id="TS03",
            criterion="R3",
            rubric_item="R3.1",
            evidence="E43",
            marks=5,
            description=(
                "Determine whether branching decisions "
                "are based on calculated values rather "
                "than hard-coded outputs."
            )
        )
    )


if __name__ == "__main__":
    main()