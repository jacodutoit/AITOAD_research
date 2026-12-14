"""
Output extraction and validation utilities.

Afrikaans-aware variant of framework.extractors.py.

This file is a DROP-IN REPLACEMENT: it exports every
name the test scripts import from framework.extractors,
and it is a strict superset of the English behaviour --
anything the English extractor accepts, this one accepts
too. It exists because the assignment students actually
received (DA2.docx) prescribes Afrikaans output labels
and status messages, while the original extractor only
knew the English wording of DA2_English.docx.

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

# How far a label may be from its value. The assignment's
# own example prints "Totale punt: 270", but students also
# write "Die hoogste punt is: 90" and "Totaal >> 270", so a
# short run of punctuation and words has to be tolerated.
LABEL_GAP = 30

# Words that must not sit between a label and its value.
# Stops the total extractor from reading the pass count out
# of "Totaal geslaag: 3".
LABEL_AVOID = (
    r"geslaag|slaag|gedruip|druip|passed|failed"
)


def extract_labelled_integer(
    text,
    labels,
    avoid=None
):

    for label in labels:

        for hit in re.finditer(
            re.escape(label),
            text,
            re.IGNORECASE
        ):

            gap = text[
                hit.end(): hit.end() + LABEL_GAP + 8
            ]

            value = re.match(
                rf"([^\d\n]{{0,{LABEL_GAP}}}?)"
                rf"(-?\d+)",
                gap
            )

            if not value:

                continue

            if avoid and re.search(
                avoid,
                value.group(1),
                re.IGNORECASE
            ):

                continue

            return int(
                value.group(2)
            )

    return None


# =========================================================
# Status Extraction
# =========================================================

# Every performance classification phrase the marker accepts.
# English first (the wording of DA2_English.docx), then the
# Afrikaans wording DA2.docx actually prescribes:
#   minder as 50      -> Swak prestasie
#   [50 en 75)        -> Gemiddelde prestasie
#   50 en meer/75+    -> Uitstekende prestasie
STATUS_PHRASES = [

    ("poor performance", "poor"),
    ("swak prestasie", "poor"),

    ("average performance", "average"),
    ("gemiddelde prestasie", "average"),

    ("excellent performance", "excellent"),
    ("uitstekende prestasie", "excellent")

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

    return sum(

        output.count(phrase)

        for phrase, _ in STATUS_PHRASES

    )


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
#
# Synonym lists are built from the actual db strings used by
# this cohort, most specific first: a generic label such as
# "totaal" must never win over "totale punt", otherwise the
# first matching line in the output decides.
#
# English wording (DA2_English.docx) is kept so this file
# remains a strict superset of the original extractor.

LABEL_TOTAL = [
    "totale punt",
    "totale punte",
    "totaal van alle",
    "totaal van al die",
    "die totaal",
    "jou totale",
    "totaal is",
    "totaal",
    "total",
    "sum",
    "som"
]

LABEL_AVERAGE = [
    "gemiddelde punt",
    "gemiddelde punte",
    "gemiddeld van",
    "die gemiddeld",
    "jou gemiddelde",
    "jou gemidelde",
    "gemiddeldde",
    "gemiddeld",
    "gemmideld",
    "gemidelde",
    "gem is",
    "gem",
    "average",
    "avg"
]

LABEL_HIGHEST = [
    "hoogste punt",
    "hoogste punte",
    "die hoogste",
    "jou hoogste",
    "hoogste",
    "maksimum",
    "maximum",
    "max"
]

LABEL_PASSED = [
    "aantal geslaag",
    "aantal slaag",
    "studente wat geslaag",
    "totaal geslaag",
    "geslaag",
    "slaag",
    "passed",
    "passes",
    "students passed"
]

LABEL_FAILED = [
    "aantal gedruip",
    "aantal druip",
    "studente wat gedruip",
    "totaal gedruip",
    "gedruip",
    "druip",
    "failed",
    "fails",
    "students failed"
]


def extract_total(text):

    return extract_labelled_integer(
        text,
        LABEL_TOTAL,
        avoid=LABEL_AVOID
    )


def extract_average(text):

    return extract_labelled_integer(
        text,
        LABEL_AVERAGE,
        avoid=LABEL_AVOID
    )


def extract_highest(text):

    return extract_labelled_integer(
        text,
        LABEL_HIGHEST,
        avoid=LABEL_AVOID
    )


def extract_passed(text):

    return extract_labelled_integer(
        text,
        LABEL_PASSED
    )


def extract_failed(text):

    return extract_labelled_integer(
        text,
        LABEL_FAILED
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
                LABEL_TOTAL
            ),

        "average":
            contains_label(
                text,
                LABEL_AVERAGE
            ),

        "highest":
            contains_label(
                text,
                LABEL_HIGHEST
            ),

        "passed":
            contains_label(
                text,
                LABEL_PASSED
            ),

        "failed":
            contains_label(
                text,
                LABEL_FAILED
            )
    }


def validate_output_order(text):

    output = normalise(
        text
    )

    # One entry per required output, in prescribed order.
    # Each entry is checked against every synonym for that
    # output and the leftmost hit wins, so a student may
    # write "Totale punt" or "Total mark" and still be
    # judged on where the value actually appears.
    slots = [

        LABEL_TOTAL,
        LABEL_AVERAGE,
        LABEL_HIGHEST,
        LABEL_PASSED,
        LABEL_FAILED

    ]

    positions = []

    for labels in slots:

        hits = [

            output.find(label)

            for label in labels

        ]

        hits = [
            pos for pos in hits if pos != -1
        ]

        if not hits:
            return False

        positions.append(min(hits))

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