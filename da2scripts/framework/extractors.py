"""
Output extraction and validation utilities.

Supports:

1. Labelled extraction
2. Synonym extraction
3. Positional extraction
4. Invariant validation
"""

import re


# =========================================================
# Generic
# =========================================================

def normalise(text):

    return text.lower().strip()


def extract_integers(text):

    return [
        int(x)
        for x in re.findall(
            r"-?\d+",
            text
        )
    ]


# =========================================================
# Label Extraction
# =========================================================

def extract_labelled_integer(
    text,
    labels
):

    for label in labels:

        pattern = (
            rf"{label}\s*[:=]?\s*(-?\d+)"
        )

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            return int(
                match.group(1)
            )

    return None


# =========================================================
# Status Extraction
# =========================================================

STATUS_PHRASES = [

    ("poor performance", "poor"),
    ("average performance", "average"),
    ("excellent performance", "excellent")

]


def find_status(text):

    output = normalise(text)

    for phrase, label in STATUS_PHRASES:

        if phrase in output:

            return label

    return None


def extract_status(text):

    return find_status(text)


def count_status_messages(text):

    output = normalise(text)

    count = 0

    count += output.count(
        "poor performance"
    )

    count += output.count(
        "average performance"
    )

    count += output.count(
        "excellent performance"
    )

    return count


def is_status_message(text):

    """
    True when the text carries a performance
    classification message.

    Language-specific subclasses override
    STATUS_PHRASES / find_status instead.
    """

    return find_status(text) is not None


# =========================================================
# Label-First Extraction
# =========================================================

def extract_total(text):

    return extract_labelled_integer(
        text,
        [
            "total",
            "sum"
        ]
    )


def extract_average(text):

    return extract_labelled_integer(
        text,
        [
            "average",
            "avg"
        ]
    )


def extract_highest(text):

    return extract_labelled_integer(
        text,
        [
            "highest",
            "maximum",
            "max"
        ]
    )


def extract_passed(text):

    return extract_labelled_integer(
        text,
        [
            "passed",
            "passes",
            "students passed"
        ]
    )


def extract_failed(text):

    return extract_labelled_integer(
        text,
        [
            "failed",
            "fails",
            "students failed"
        ]
    )


# =========================================================
# Positional Fallback Extraction
# =========================================================

def infer_output_values(text):

    """
    Assumes assignment ordering.

    Total
    Average
    Highest
    Passed
    Failed
    Status
    """

    numbers = extract_integers(
        text
    )

    if len(numbers) < 5:

        return {}

    return {

        "total":
            numbers[0],

        "average":
            numbers[1],

        "highest":
            numbers[2],

        "passed":
            numbers[3],

        "failed":
            numbers[4]
    }


def get_total(text):

    value = extract_total(
        text
    )

    if value is not None:
        return value

    fallback = infer_output_values(
        text
    )

    return fallback.get(
        "total"
    )


def get_average(text):

    value = extract_average(
        text
    )

    if value is not None:
        return value

    fallback = infer_output_values(
        text
    )

    return fallback.get(
        "average"
    )


def get_highest(text):

    value = extract_highest(
        text
    )

    if value is not None:
        return value

    fallback = infer_output_values(
        text
    )

    return fallback.get(
        "highest"
    )


def get_passed(text):

    value = extract_passed(
        text
    )

    if value is not None:
        return value

    fallback = infer_output_values(
        text
    )

    return fallback.get(
        "passed"
    )


def get_failed(text):

    value = extract_failed(
        text
    )

    if value is not None:
        return value

    fallback = infer_output_values(
        text
    )

    return fallback.get(
        "failed"
    )


# =========================================================
# Output Validation
# =========================================================

def contains_label(
    text,
    labels
):

    for label in labels:

        if re.search(
            label,
            text,
            re.IGNORECASE
        ):
            return True

    return False


def validate_output_labels(text):

    return {

        "total":
            contains_label(
                text,
                ["total", "sum"]
            ),

        "average":
            contains_label(
                text,
                ["average", "avg"]
            ),

        "highest":
            contains_label(
                text,
                [
                    "highest",
                    "maximum",
                    "max"
                ]
            ),

        "passed":
            contains_label(
                text,
                [
                    "passed",
                    "passes"
                ]
            ),

        "failed":
            contains_label(
                text,
                [
                    "failed",
                    "fails"
                ]
            )
    }


def validate_output_order(text):

    output = normalise(
        text
    )

    keywords = [

        "total",
        "average",
        "highest",
        "passed",
        "failed"

    ]

    positions = []

    for item in keywords:

        pos = output.find(
            item
        )

        if pos == -1:
            return False

        positions.append(pos)

    return (
        positions
        ==
        sorted(positions)
    )

def extract_output_values(text):
    """
    Extract all semantic values from student output.
    """

    return {

        "total":
            get_total(text),

        "average":
            get_average(text),

        "highest":
            get_highest(text),

        "passed":
            get_passed(text),

        "failed":
            get_failed(text),

        "status":
            extract_status(text)
    }

def output_lines(text):

    return [

        line.strip()

        for line in text.splitlines()

        if line.strip()

    ]

# =========================================================
# Invariants
# =========================================================

def validate_pass_fail_invariant(
    passed,
    failed,
    n
):

    if (
        passed is None
        or failed is None
    ):
        return False

    return (
        passed + failed
        == n
    )


def validate_highest_invariant(
    highest,
    marks
):

    if highest is None:
        return False

    return (
        highest
        ==
        max(marks)
    )


def validate_average_invariant(
    total,
    average,
    count
):

    if (
        total is None
        or average is None
    ):
        return False

    return (
        average
        ==
        total // count
    )