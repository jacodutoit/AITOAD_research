"""
Output parsing utilities.
"""

import re


def extract_integers(text):

    return [
        int(x)
        for x in re.findall(
            r"-?\d+",
            text
        )
    ]


def extract_max_candidate(text):

    values = extract_integers(text)

    if not values:
        return None

    return max(values)