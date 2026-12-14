"""
Assessment invariant validation functions.

These functions validate relationships
between extracted program outputs and
known assessment inputs.
"""


def pass_fail_count_valid(
    passed,
    failed,
    count
):
    """
    I01

    Passed + Failed = Number of students
    """

    if (
        passed is None
        or failed is None
    ):
        return False

    return (
        passed + failed
        == count
    )


def highest_mark_valid(
    highest,
    marks
):
    """
    I02 / I03

    Highest mark must equal
    the maximum entered mark.
    """

    if highest is None:
        return False

    if not marks:
        return False

    return (
        highest
        == max(marks)
    )


def average_valid(
    total,
    average,
    count
):
    """
    I04

    Average = Total // Count
    """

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


def total_valid(
    total,
    marks
):
    """
    I05

    Total = Sum(Marks)
    """

    if total is None:
        return False

    return (
        total
        ==
        sum(marks)
    )


def single_status_message(
    count
):
    """
    I06

    Exactly one status
    message should appear.
    """

    return count == 1


def status_last_line(
    lines
):
    """
    I07

    Status message should appear
    at the end of the output.
    """

    if not lines:
        return False

    from .extractors import is_status_message

    return is_status_message(
        lines[-1]
    )


def mark_range_valid(
    marks
):
    """
    I08

    Every mark must satisfy:
    0 <= mark <= 100
    """

    return all(

        0 <= mark <= 100

        for mark in marks
    )


def student_count_valid(
    n
):
    """
    I09

    n > 0
    """

    return n > 0